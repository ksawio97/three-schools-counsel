import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from google import genai
from google.genai import types

from utils.data import (
    BEST_THERAPIST_ANSWERS_FILE,
    LLM_ANSWERS_FILE,
    LLM_ANSWERS_TEST_FILE,
    ROOT,
    get_dataset_df,
    get_questions_df,
    get_worked_on_question_ids,
    load_config,
)

# filled in per question with the word count of the paired therapist answer (length matching)
TARGET_WORDS = "{target_words}"


def choose_questions(df: pd.DataFrame, topic: str) -> pd.DataFrame:
    """Questions to generate LLM answers for: the same ones that have a therapist answer (paired design)."""
    ids = get_worked_on_question_ids(topic)
    questions_df = get_questions_df(df, topic).set_index("questionID")
    # same order as the therapist answers file
    return questions_df.loc[ids].reset_index()


def therapist_word_counts() -> dict[int, int]:
    answers = json.loads(BEST_THERAPIST_ANSWERS_FILE.read_text())
    return {a["questionID"]: len(a["answerText"].split()) for a in answers}


def load_output(path: Path, metadata: dict) -> dict:
    """Existing output file to resume, or a new one. Crashes if the file was made with other settings."""
    if not path.exists():
        return {"metadata": {**metadata, "createdAt": datetime.now(timezone.utc).isoformat()}, "responses": []}
    output = json.loads(path.read_text())
    existing = {k: v for k, v in output["metadata"].items() if k != "createdAt"}
    if existing != metadata:
        raise ValueError(f"{path} was made with other settings:\n  file:    {existing}\n  current: {metadata}\n"
                         "Use --output for a new file, or move/delete the old one.")
    return output


def save_output(path: Path, output: dict):
    """Write to a temp file and rename it, so a crash mid-write never corrupts the results."""
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(output, indent=2, ensure_ascii=False))
    tmp.replace(path)


def parse_response(response: types.GenerateContentResponse) -> dict:
    """Answer text plus why generation stopped; blocked or empty answers are marked as refused."""
    candidate = response.candidates[0] if response.candidates else None
    finish = candidate.finish_reason.value if candidate and candidate.finish_reason else None
    feedback = response.prompt_feedback
    block = feedback.block_reason.value if feedback and feedback.block_reason else None
    text = response.text
    return {
        "answerText": text,
        "refused": block is not None or not text or finish not in ("STOP", "MAX_TOKENS"),
        "finishReason": finish,
        "blockReason": block,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--test", action="store_true", help="use generation_test settings")
    parser.add_argument("--output", type=Path, help=f"output JSON file (default: {LLM_ANSWERS_FILE.relative_to(ROOT)}, "
                                                    f"with --test: {LLM_ANSWERS_TEST_FILE.relative_to(ROOT)})")
    args = parser.parse_args()

    cfg = load_config()
    topic = cfg["data"]["topic"]
    gen = cfg["generation_test" if args.test else "generation"]
    out_file = args.output or (LLM_ANSWERS_TEST_FILE if args.test else LLM_ANSWERS_FILE)
    prompt_template = (ROOT / gen["prompt_file"]).read_text().strip()
    if TARGET_WORDS not in prompt_template:
        print(f"Warning: {gen['prompt_file']} has no {TARGET_WORDS}, answers are not length-matched")
    metadata = {  # the same for every response, so stored once
        "topic": topic,
        "model": gen["model"],
        "temperature": gen["temperature"],
        "promptFile": gen["prompt_file"],
        "promptSha256": hashlib.sha256(prompt_template.encode()).hexdigest(),
    }

    # checked before any API call; resume skips questions already answered (refusals included)
    output = load_output(out_file, metadata)
    done = {r["questionID"] for r in output["responses"]}

    questions = choose_questions(get_dataset_df(), topic)
    target_words = therapist_word_counts()
    if args.test:
        questions = questions.head(gen["n_questions"])

    load_dotenv()  # reads GEMINI_API_KEY from .env
    client = genai.Client()
    out_file.parent.mkdir(parents=True, exist_ok=True)

    for q in questions.itertuples():
        if q.questionID in done:
            continue
        target = target_words[q.questionID]
        system_prompt = prompt_template.replace(TARGET_WORDS, str(target))
        config = types.GenerateContentConfig(system_instruction=system_prompt, temperature=gen["temperature"])
        # API errors (quota, network) raise here; finished answers are already saved, so just re-run
        response = client.models.generate_content(
            model=gen["model"], contents=f"{q.questionTitle}\n\n{q.questionText}", config=config
        )
        record = {
            "questionID": int(q.questionID),  # numpy int64 is not JSON-serializable
            "questionTitle": q.questionTitle,
            "questionText": q.questionText,
            "targetWords": target,
            "modelVersion": response.model_version,  # exact version the API served
            **parse_response(response),
            "generatedAt": datetime.now(timezone.utc).isoformat(),
        }
        output["responses"].append(record)
        save_output(out_file, output)  # after every answer
        status = f"REFUSED ({record['blockReason'] or record['finishReason']})" if record["refused"] \
            else f"{len(record['answerText'].split())} words (target {target})"
        print(f"{q.questionID}: {status}")

    refused = [r["questionID"] for r in output["responses"] if r["refused"]]
    generated = len(output["responses"]) - len(done)
    print(f"{generated} generated now, {len(done)} loaded from file -> {len(output['responses'])} responses in {out_file} "
          f"({len(refused)} refused: {refused})")


if __name__ == "__main__":
    main()
