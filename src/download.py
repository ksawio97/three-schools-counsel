from utils.data import DATA_FILE, META_FILE, download_dataset, verify_dataset_file


def main():
    if DATA_FILE.exists() and META_FILE.exists():
        verify_dataset_file()
        print("Dataset files already exist and match the recorded sha256; skipping download.")
        return

    # loads the pinned REVISION, checks the row count, writes parquet + metadata
    ds = download_dataset()
    print(ds)
    print(f"Metadata -> {META_FILE}")


if __name__ == "__main__":
    main()
