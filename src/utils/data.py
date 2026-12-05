import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import yaml
from datasets import load_dataset

DATASET_ID = "nbertagnolli/counsel-chat"
REVISION = "17501f72697cf8018aaf496162e9dc1408a64e67"
EXPECTED_ROWS = 2775

# paths are resolved from the repo root, so scripts work from any working directory
ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "data" / "raw"
DATA_FILE = RAW_DIR / "counsel-chat.parquet"
META_FILE = RAW_DIR / "counsel-chat.metadata.json"
RESERVED_IDS_FILE = ROOT / "data" / "processed" / "therapist_reserved_question_ids.json"
BEST_THERAPIST_ANSWERS_FILE = ROOT / "data" / "processed" / "best_therapist_answers.json"
LLM_ANSWERS_FILE = ROOT / "data" / "processed" / "llm_answers.json"
LLM_ANSWERS_TEST_FILE = ROOT / "data" / "processed" / "llm_answers_test.json"
EXPERIMENT_CONFIG = ROOT / "configs" / "experiment.yaml"


def load_config() -> dict:
    with EXPERIMENT_CONFIG.open() as file:
        cfg = yaml.safe_load(file)
    data = cfg["data"]
    if data["worked_on_questions"] > data["reserved_questions"]:
        raise ValueError(
            f"worked_on_questions ({data['worked_on_questions']}) must not exceed "
            f"reserved_questions ({data['reserved_questions']})"
        )
    return cfg


# fingerprint for data, if something changes in the dataset, this will change too
def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def get_dataset():
    ds = load_dataset(DATASET_ID, revision=REVISION)["train"]
    if ds.num_rows != EXPECTED_ROWS:
        raise ValueError(f"Expected {EXPECTED_ROWS} rows, got {ds.num_rows}")
    return ds


def download_dataset():
    """Download the pinned revision to DATA_FILE and write its metadata (incl. sha256) to META_FILE."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    ds = get_dataset()
    ds.to_parquet(DATA_FILE)

    metadata = {
        "dataset_id": DATASET_ID,
        "revision": REVISION,
        "split": "train",
        "downloaded_at": datetime.now(timezone.utc).isoformat(),
        "num_rows": ds.num_rows,
        "columns": ds.column_names,
        "file": str(DATA_FILE.relative_to(ROOT)),
        "file_sha256": sha256(DATA_FILE),
        "license": ds.info.license,
        "citation": ds.info.citation,
    }
    META_FILE.write_text(json.dumps(metadata, indent=2, ensure_ascii=False))
    return ds


def verify_dataset_file():
    """Raise if DATA_FILE does not match the sha256 recorded in META_FILE."""
    expected = json.loads(META_FILE.read_text())["file_sha256"]
    actual = sha256(DATA_FILE)
    if actual != expected:
        raise ValueError(
            f"{DATA_FILE} sha256 {actual} does not match {META_FILE} ({expected}). "
            "Delete the parquet file and re-run download.py."
        )


def get_dataset_df() -> pd.DataFrame:
    if not DATA_FILE.exists() or not META_FILE.exists():
        download_dataset()
    verify_dataset_file()
    return pd.read_parquet(DATA_FILE)


def clean_answers(df: pd.DataFrame) -> pd.DataFrame:
    """Drop rows with an empty answer and exact duplicate answers to the same question."""
    has_answer = df["answerText"].fillna("").str.strip() != ""
    return df[has_answer].drop_duplicates(["questionID", "answerText"]).reset_index(drop=True)


def get_questions_df(df: pd.DataFrame, topic: str) -> pd.DataFrame:
    cols = ["questionID", "questionTitle", "questionText", "questionLink"]
    return df.loc[df["topic"] == topic, cols].drop_duplicates("questionID").reset_index(drop=True)


def get_worked_on_question_ids(topic: str | None = None) -> list[int]:
    """Questions that have a therapist answer selected; LLM answers are generated for these (paired design)."""
    with BEST_THERAPIST_ANSWERS_FILE.open() as file:
        answers = json.load(file)
    if topic is not None and any(a["topic"] != topic for a in answers):
        raise ValueError(f"Therapist answers do not match topic '{topic}'. Re-run sample.py.")
    return [a["questionID"] for a in answers]


def choose_questions(df: pd.DataFrame, topic: str) -> pd.DataFrame:
    """Questions to generate LLM answers for: the same ones that have a therapist answer (paired design)."""
    ids = get_worked_on_question_ids(topic)
    questions_df = get_questions_df(df, topic).set_index("questionID")
    # same order as the therapist answers file
    return questions_df.loc[ids].reset_index()


def therapist_word_counts() -> dict[int, int]:
    answers = json.loads(BEST_THERAPIST_ANSWERS_FILE.read_text())
    return {a["questionID"]: len(a["answerText"].split()) for a in answers}
