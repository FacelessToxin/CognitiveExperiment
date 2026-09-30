import csv
from pathlib import Path
import shutil

import kagglehub

DATA_DIR = Path(__file__).resolve().parent


def ensure_dataset_csv(dataset_handle: str, output_name: str) -> Path:
  output_path = DATA_DIR / output_name
  if output_path.exists():
    print(f"Already downloaded: {output_path.name}")
    return output_path

  downloaded_path = Path(kagglehub.dataset_download(dataset_handle))
  csv_files = sorted(downloaded_path.rglob("*.csv"))
  if not csv_files:
    raise RuntimeError(f"No CSV files found in dataset '{dataset_handle}'")

  if len(csv_files) == 1:
    shutil.copy2(csv_files[0], output_path)
  elif {path.stem.lower() for path in csv_files} == {"fake", "true"}:
    with output_path.open("w", newline="", encoding="utf-8") as output_file:
      reader = None
      writer = None
      for csv_path in csv_files:
        with csv_path.open("r", newline="", encoding="utf-8") as input_file:
          current_reader = csv.DictReader(input_file)
          if reader is None:
            reader = current_reader
            fieldnames = [*reader.fieldnames, "label"]
            writer = csv.DictWriter(output_file, fieldnames=fieldnames)
            writer.writeheader()
          elif current_reader.fieldnames != reader.fieldnames:
            raise RuntimeError("Fake.csv and True.csv have different columns")

          for row in current_reader:
            row["label"] = csv_path.stem
            writer.writerow(row)
  else:
    found_files = ", ".join(str(path.relative_to(downloaded_path)) for path in csv_files)
    raise RuntimeError(
      f"Expected one CSV or Fake.csv and True.csv in dataset '{dataset_handle}', found: {found_files}"
    )

  print(f"Downloaded {dataset_handle} to {output_path.name}")
  return output_path


ensure_dataset_csv("losif01/mit-ai-news-dataset", "Ai_data.csv")
ensure_dataset_csv("emineyetm/fake-news-detection-datasets", "Fake_data.csv")