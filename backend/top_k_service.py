import itertools
import math, copy
from typing import List, Tuple, Dict
from dataclasses import dataclass, field

# === REAL OPENAI SCORING ===
from llm_answer_service import LLMAnswerService
llm = LLMAnswerService()

def relevance_score(hotel_review: str, query: str) -> float:
    return llm.get_relevance_score(query, hotel_review)

def diversity_score(r1: str, r2: str) -> float:
    return llm.get_diversity_score(r1, r2)


@dataclass
class State:
    query: str
    hotels: List[str]  # list of review texts
    candidates: List[Tuple[str, ...]]
    k: int
    rel_cache: Dict[str, float] = field(default_factory=dict)
    div_cache: Dict[Tuple[str, str], float] = field(default_factory=dict)
    survivors: List[int] = field(default_factory=list)
    calls_rel: int = 0
    calls_div: int = 0


def q_key(a, b):
    return tuple(sorted((a, b)))


def unknown_questions(state: State):
    qs = []

    # relevance questions
    for i, h in enumerate(state.hotels):
        if h not in state.rel_cache:
            qs.append(("rel", i))

    # diversity questions
    for i in range(len(state.hotels)):
        for j in range(i + 1, len(state.hotels)):
            key = q_key(state.hotels[i], state.hotels[j])
            if key not in state.div_cache:
                qs.append(("div", i, j))

    return qs


def candidate_bounds(state: State, cand: Tuple[str, ...]):
    lb, unknown = 0.0, 0

    for h in cand:
        if h in state.rel_cache:
            lb += state.rel_cache[h]
        else:
            unknown += 1

    for a, b in itertools.combinations(cand, 2):
        key = q_key(a, b)
        if key in state.div_cache:
            lb += state.div_cache[key]
        else:
            unknown += 1

    ub = lb + unknown * 1.0
    return lb, ub, unknown


def recompute_survivors(state: State):
    bounds = [candidate_bounds(state, c) for c in state.candidates]
    best_lower = max(lb for lb, _, _ in bounds)
    survivors = [i for i, (lb, ub, _) in enumerate(bounds) if ub >= best_lower]
    return survivors


def simulate_best_case(state: State, q):
    s = copy.deepcopy(state)
    if q[0] == "rel":
        _, i = q
        s.rel_cache[s.hotels[i]] = 1.0
    else:
        _, i, j = q
        s.div_cache[q_key(s.hotels[i], s.hotels[j])] = 1.0

    s.survivors = recompute_survivors(s)
    return s


def mvc_size_greedy(state: State):
    if len(state.survivors) <= 1:
        return 0

    competitors = set(state.survivors) - {state.survivors[0]}
    if not competitors:
        return 0

    unknowns = unknown_questions(state)
    picks = 0

    while competitors:
        best_q, best_gain, best_cov = None, 0, set()

        for q in unknowns:
            cov = set()
            for idx in competitors:
                cand = state.candidates[idx]

                if q[0] == "rel":
                    _, i = q
                    if state.hotels[i] in cand:
                        cov.add(idx)
                else:
                    _, i, j = q
                    if state.hotels[i] in cand and state.hotels[j] in cand:
                        cov.add(idx)

            if len(cov & competitors) > best_gain:
                best_gain = len(cov & competitors)
                best_q = q
                best_cov = cov

        if best_gain == 0:
            break

        competitors -= best_cov
        picks += 1

    return picks


def choose_next_question(state: State):
    unknowns = unknown_questions(state)
    best_q, best_mvc = None, math.inf

    for q in unknowns:
        sim = simulate_best_case(state, q)
        mvc = mvc_size_greedy(sim)

        if mvc < best_mvc:
            best_q, best_mvc = q, mvc

    return best_q


def run_top_k(query: str, hotels: List[str], k: int = 3):
    print("🚀 OpenAI Top-K elimination started")

    candidates = list(itertools.combinations(hotels, k))
    state = State(query=query, hotels=hotels, candidates=candidates, k=k)
    state.survivors = list(range(len(candidates)))

    iteration = 0
    max_iterations = 30  # TEMPORARY SAFE LIMIT

    while len(state.survivors) > 1 and iteration < max_iterations:
        iteration += 1
        print(f"🔁 Iteration {iteration} — survivors: {len(state.survivors)}")

        q = choose_next_question(state)
        if q is None:
            print("❌ No more questions.")
            break

        if q[0] == "rel":
            _, i = q
            if hotels[i] not in state.rel_cache:
                state.rel_cache[hotels[i]] = relevance_score(hotels[i], query)
                state.calls_rel += 1
        else:
            _, i, j = q
            key = q_key(hotels[i], hotels[j])
            if key not in state.div_cache:
                state.div_cache[key] = diversity_score(hotels[i], hotels[j])
                state.calls_div += 1

        state.survivors = recompute_survivors(state)
        print(f"🔍 Survivors now: {len(state.survivors)}")

    best_idx = state.survivors[0]
    print("🏁 FINAL TOP-K FOUND")

    return list(state.candidates[best_idx])
