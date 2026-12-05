import hashlib
import json

import pandas as pd

from utils.data import (
    BEST_THERAPIST_ANSWERS_FILE,
    RESERVED_IDS_FILE,
    clean_answers,
    get_dataset_df,
    load_config,
)


def tiebreak_key(seed: int, question_id: int) -> int:
    """Pseudo-random key that depends only on the seed and the question ID,
    so adding or removing other questions does not change the order of the rest."""
    digest = hashlib.sha256(f"{seed}:{question_id}".encode()).digest()
    return int.from_bytes(digest[:8], "big")


# most upvoted questions for the topic; ties are broken by a seeded per-question random key
def choose_question_ids_to_reserve(df: pd.DataFrame, n_samples: int, topic: str, seed: int) -> list[int]:
    df = df[df["topic"] == topic]
    print(f"Found {df['questionID'].nunique()} questions for topic '{topic}'")
    best = df.groupby("questionID")["upvotes"].max().reset_index()
    best["tiebreak"] = [tiebreak_key(seed, qid) for qid in best["questionID"]]
    best = best.sort_values(["upvotes", "tiebreak"], ascending=[False, True])
    return best["questionID"].head(n_samples).tolist()


# best therapist answer for each of the first `worked_on_samples` reserved questions (reserved order kept)
def get_best_therapist_answers_for_question_ids(df: pd.DataFrame, question_ids: list[int], worked_on_samples: int) -> pd.DataFrame:
    selected = question_ids[:worked_on_samples]
    df = df[df["questionID"].isin(selected)].drop(columns=["views"])
    df = df.sort_values("upvotes", ascending=False, kind="stable").groupby("questionID").head(1)
    return df.set_index("questionID").loc[selected].reset_index()


def main():
    cfg = load_config()
    topic = cfg["data"]["topic"]
    df = clean_answers(get_dataset_df())

    reserved_question_ids = choose_question_ids_to_reserve(df, cfg["data"]["reserved_questions"], topic, cfg["seed"])

    RESERVED_IDS_FILE.parent.mkdir(parents=True, exist_ok=True)
    RESERVED_IDS_FILE.write_text(json.dumps({"topic": topic, "question_ids": reserved_question_ids}, indent=2))
    print(f"{len(reserved_question_ids)} question ids -> {RESERVED_IDS_FILE}")

    best = get_best_therapist_answers_for_question_ids(df, reserved_question_ids, cfg["data"]["worked_on_questions"])
    BEST_THERAPIST_ANSWERS_FILE.write_text(best.to_json(orient="records", indent=2))
    print(f"{len(best)} therapist answers -> {BEST_THERAPIST_ANSWERS_FILE}")


if __name__ == "__main__":
    main()
