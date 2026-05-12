import pandas as pd

INPUT_PATH = "data/Hotel_Reviews.csv"
OUTPUT_PATH = "data/Hotels_Cleaned.csv"

print("📥 Loading dataset…")
df = pd.read_csv(INPUT_PATH)

# Remove bad rows
df = df[df["Positive_Review"].notna()]
df = df[df["Positive_Review"].str.lower() != "no positive"]

# Keep only Hotel_Name + Positive_Review
df = df[["Hotel_Name", "Positive_Review"]]

print(f"Original rows: {len(df)}")

# Clean duplicates → keep the longest review for each hotel
df["review_length"] = df["Positive_Review"].str.len()
df_cleaned = df.sort_values("review_length", ascending=False) \
               .groupby("Hotel_Name", as_index=False) \
               .first()

df_cleaned = df_cleaned[["Hotel_Name", "Positive_Review"]]

print(f"Cleaned hotels: {len(df_cleaned)}")

df_cleaned.to_csv(OUTPUT_PATH, index=False)
print(f"✔ Saved cleaned dataset to {OUTPUT_PATH}")
