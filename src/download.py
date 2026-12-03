import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from datasets import load_dataset
from huggingface_hub import HfApi

DATASET_ID = "nbertagnolli/counsel-chat"
RAW_DIR = Path("data/raw")
REVISION = "17501f72697cf8018aaf496162e9dc1408a64e67"
DATA_FILE = RAW_DIR / "counsel-chat.parquet"
META_FILE = RAW_DIR / "counsel-chat.metadata.json"

# fingerprint for data, if something changes in the dataset, this will change too
def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)


    # Exact version (commit) of the dataset on Hugging Face
    revision = HfApi().dataset_info(DATASET_ID).sha
    
    ds = load_dataset("nbertagnolli/counsel-chat")['train']
    ds.to_parquet(RAW_DIR / "counsel-chat.parquet")

    metadata = {
        "dataset_id": DATASET_ID,
        "revision": revision,
        "split": "train",
        "downloaded_at": datetime.now(timezone.utc).isoformat(),
        "num_rows": ds.num_rows,
        "columns": ds.column_names,
        "file": str(DATA_FILE),
        "file_sha256": sha256(DATA_FILE),
        "license": ds.info.license,
        "citation": ds.info.citation,
    }
    META_FILE.write_text(json.dumps(metadata, indent=2, ensure_ascii=False))

    print(ds)
    print(f"Metadata -> {META_FILE}")


if __name__ == "__main__":
    main()