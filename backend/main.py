from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import pandas as pd

from top_k_service import run_top_k

CSV_PATH = "data/Hotels_Cleaned.csv"
COL_HOTEL_NAME = "Hotel_Name"
COL_POS_REVIEW = "Positive_Review"
NUM_CANDIDATES = 10

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

print("📥 Loading dataset...")
df = pd.read_csv(CSV_PATH)

df = df[df[COL_POS_REVIEW].notna()]
df = df[df[COL_POS_REVIEW].str.lower() != "no positive"]

records = df[[COL_HOTEL_NAME, COL_POS_REVIEW]].head(NUM_CANDIDATES).to_dict(orient="records")
TOTAL = len(records)
print(f"✔ Loaded {TOTAL} hotel reviews.")


class TopKRequest(BaseModel):
    query: str
    k: int


@app.post("/topk")
def topk_api(body: TopKRequest):
    if body.k < 1 or body.k > TOTAL:
        raise HTTPException(400, f"K must be between 1 and {TOTAL}")

    reviews = [rec[COL_POS_REVIEW] for rec in records]
    selected_reviews = run_top_k(body.query, reviews, body.k)

    output = []
    for review in selected_reviews:
        idx = reviews.index(review)
        output.append({
            "hotel_name": records[idx][COL_HOTEL_NAME],
            "review": records[idx][COL_POS_REVIEW]
        })

    return {"top_k_hotels": output}




