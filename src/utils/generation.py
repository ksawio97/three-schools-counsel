import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from utils.llms_backends import get_backend
from utils.data import ROOT, therapist_word_counts

# filled in per question with the word count of the paired therapist answer (length matching)
TARGET_WORDS = "{target_words}"


class GenerationHandler:
    """Generation context for one run: settings, prompt, metadata and the backend chosen from the model name."""

    def __init__(self, gen: dict, topic: str):
        self.gen = gen
        self.prompt_template = (ROOT / gen["prompt_file"]).read_text().strip()
        if TARGET_WORDS not in self.prompt_template:
            print(f"Warning: {gen['prompt_file']} has no {TARGET_WORDS}, answers are not length-matched")

        self.metadata = {  # the same for every response, so stored once
            "topic": topic,
            "model": gen["model"],
            "temperature": gen["temperature"],
            "promptFile": gen["prompt_file"],
            "promptSha256": hashlib.sha256(self.prompt_template.encode()).hexdigest(),
        }

        self.backend = get_backend(gen["model"], gen["temperature"])

    def run(self, questions: pd.DataFrame, out_file: Path):
        """Generate answers one by one, saving the file after each; resumes questions already in out_file."""
        output = self._load_output(out_file)  # checked before any API call
        done = {r["questionID"] for r in output["responses"]}  # refusals included, not retried
        target_words = therapist_word_counts()
        out_file.parent.mkdir(parents=True, exist_ok=True)

        for q in questions.itertuples():
            if q.questionID in done:
                continue
            target = target_words[q.questionID]
            # API errors (quota, network) raise here; finished answers are already saved, so just re-run
            result = self.backend.generate(
                self.prompt_template.replace(TARGET_WORDS, str(target)), f"{q.questionTitle}\n\n{q.questionText}"
            )
            record = {
                "questionID": int(q.questionID),  # numpy int64 is not JSON-serializable
                "questionTitle": q.questionTitle,
                "questionText": q.questionText,
                "targetWords": target,
                **result,
                "generatedAt": datetime.now(timezone.utc).isoformat(),
            }
            output["responses"].append(record)
            self._save_output(out_file, output)
            status = f"REFUSED ({record['blockReason'] or record['finishReason']})" if record["refused"] \
                else f"{len(record['answerText'].split())} words (target {target})"
            print(f"{q.questionID}: {status}")

        refused = [r["questionID"] for r in output["responses"] if r["refused"]]
        generated = len(output["responses"]) - len(done)
        print(f"{generated} generated now, {len(done)} loaded from file -> {len(output['responses'])} responses "
              f"in {out_file} ({len(refused)} refused: {refused})")

    def _load_output(self, path: Path) -> dict:
        """Existing output file to resume, or a new one. Crashes if the file was made with other settings."""
        if not path.exists():
            return {"metadata": {**self.metadata, "createdAt": datetime.now(timezone.utc).isoformat()}, "responses": []}
        output = json.loads(path.read_text())
        existing = {k: v for k, v in output["metadata"].items() if k != "createdAt"}
        if existing != self.metadata:
            raise ValueError(f"{path} was made with other settings:\n  file:    {existing}\n  current: {self.metadata}\n"
                             "Use --output for a new file, or move/delete the old one.")
        return output

    # not effective bcs, on every response there's a full rewrite of the file, but it avoids corruption if the process is killed mid-write and for not a lot of responses it's not a big deal;
    @staticmethod
    def _save_output(path: Path, output: dict):
        """Write to a temp file and rename it, so a crash mid-write never corrupts the results."""
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(output, indent=2, ensure_ascii=False))
        tmp.replace(path)
