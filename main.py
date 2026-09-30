from pathlib import Path

import pandas as pd


DATA_DIR = Path(__file__).resolve().parent / "data"


def load_datasets() -> tuple[pd.DataFrame, pd.DataFrame]:
    ai_path = DATA_DIR / "Ai_data.csv"
    fake_path = DATA_DIR / "Fake_data.csv"
    missing_files = [path.name for path in (ai_path, fake_path) if not path.is_file()]
    if missing_files:
        missing = ", ".join(missing_files)
        raise FileNotFoundError(
            f"Missing data files: {missing}. Run 'uv run python data/download_data.py' first."
        )

    ai_data = pd.read_csv(ai_path)
    fake_data = pd.read_csv(fake_path)
    if ai_data.empty or fake_data.empty:
        raise ValueError("One or both dataset CSV files are empty")
    if "label" not in fake_data.columns:
        raise ValueError("Fake_data.csv is missing its 'label' column")

    labels = set(fake_data["label"].dropna().unique())
    if labels != {"Fake", "True"}:
        raise ValueError(f"Unexpected labels in Fake_data.csv: {sorted(labels)}")

    return ai_data, fake_data


def main():
    ai_data, fake_data = load_datasets()
    print(f"AI dataset: {len(ai_data)} rows, {len(ai_data.columns)} columns")
    print(f"Fake-news dataset: {len(fake_data)} rows")
    print(f"Labels: {fake_data['label'].value_counts().to_dict()}")


if __name__ == "__main__":
    main()
