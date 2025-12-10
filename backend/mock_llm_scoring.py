import random

# TEMP Mock Scoring
def relevance_score(review: str, query: str) -> float:
    return round(random.uniform(0.4, 0.9), 3)

def diversity_score(h1: str, h2: str) -> float:
    return round(random.uniform(0.2, 0.95), 3)
