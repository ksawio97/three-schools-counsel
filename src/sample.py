import json
import random
from pathlib import Path

import pandas as pd

DATA_FILE = Path("data/raw/counsel-chat.parquet")
QUESTION_IDS_FILE = Path("data/processed/sample_question_ids.json")
BEST_THERAPIST_ANSWERS_FILE = Path("data/processed/best_therapist_answers.json")
N_SAMPLES = 50
THERAPIST_SAMPLES = 25
LLM_SAMPLES = 50 - THERAPIST_SAMPLES # 25
SEED = 42

TOPIC = 'depression'

# get top rated answears for the topic
def get_sample_question_ids(df: pd.DataFrame, n_samples: int = N_SAMPLES, seed: int = SEED, topic: str = TOPIC) -> list[int]:
    df = df[df["topic"] == topic].sort_values("upvotes", ascending=False)

    print(f"Found {len(df['questionID'].unique())} questions for topic '{topic}'")
    # get N_SAMPLES of the most upvoted questions for the topic
    sample = df['questionID'].drop_duplicates().head(n_samples).tolist()
    return sample

# get the best therapist answer for each question id
def get_best_therapist_answers_for_question_ids(df: pd.DataFrame, question_ids: list[int], therapist_samples: int = THERAPIST_SAMPLES) -> pd.DataFrame:
    # filter the dataframe to only include the question ids in the list
    df = df[df['questionID'].isin(question_ids)].drop(["views"], axis=1)
    # get the best answer for each question id
    df = df.sort_values("upvotes", ascending=False).head(therapist_samples).groupby("questionID").head(1)

    return df

def main():
    df = pd.read_parquet(DATA_FILE)

    sample = get_sample_question_ids(df, n_samples=N_SAMPLES, seed=SEED, topic=TOPIC)

    QUESTION_IDS_FILE.parent.mkdir(parents=True, exist_ok=True)
    QUESTION_IDS_FILE.write_text(json.dumps({"seed": SEED, "topic": TOPIC, "question_ids": sample}, indent=2))
    print(f"{len(sample)} question ids -> {QUESTION_IDS_FILE}")

    best_answers = get_best_therapist_answers_for_question_ids(df, sample)

    BEST_THERAPIST_ANSWERS_FILE.parent.mkdir(parents=True, exist_ok=True)
    BEST_THERAPIST_ANSWERS_FILE.write_text(best_answers.to_json(orient="records", indent=2))



if __name__ == "__main__":
    main()
