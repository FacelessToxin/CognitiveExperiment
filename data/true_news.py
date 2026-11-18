"""Build the cleaned set of human-written TRUE news items (condition: Human-True).

Source: News Category Dataset (Misra, 2022), HuffPost articles 2012-2022.
Kaggle handle: rmisra/news-category-dataset

Steps
1. Download the dataset with kagglehub (or reuse a local copy).
2. Keep only neutral sections (science, environment, travel, tech, ...).
3. Drop political, violent, religious, health and celebrity items, listicles,
   questions and video teasers.
4. Drop leads that are cut off mid-sentence and leads outside 18-60 words.
5. Keep the hand-picked items listed in SELECTED_HEADLINES.
6. Standardize punctuation (curly quotes -> straight, em dash -> hyphen),
   so punctuation cannot reveal whether an item is human- or AI-written.

Output: True_clean.csv with columns
id, category, date, headline, lead, words_total, source_url
"""

import csv
import json
import re
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent
OUTPUT_NAME = "True_clean.csv"
DATASET_HANDLE = "rmisra/news-category-dataset"

NEUTRAL_CATEGORIES = {
    "SCIENCE", "WEIRD NEWS", "ENVIRONMENT", "GREEN", "TECH", "TRAVEL",
    "EDUCATION", "ARTS & CULTURE", "FOOD & DRINK", "TASTE",
}

EXCLUDE_WORDS = re.compile(
    r"\b(trump|obama|clinton|gop|democrat|republican|senat|congress|president|"
    r"election|vote|police|cop|shoot|gun|kill|murder|sex|abortion|immigra|muslim|"
    r"islam|christian|church|racis|gay|lgbt|transgender|war|terror|attack|isis|"
    r"russia|putin|israel|china|climate|vaccin|covid|cancer|drug|weed|marijuana|"
    r"alcohol|beer|wine|celebrit|kardashian)\b",
    re.I,
)
LISTICLE = re.compile(
    r"^\d+|\b\d+ (ways|things|reasons|tips|places|photos|best)\b|\?|!|photos|"
    r"video|watch|here's|how to",
    re.I,
)

# Hand-picked after filtering: factual, news-like, complete one-sentence lead.
SELECTED_HEADLINES = [
    "After A Year In Space, NASA Astronaut",
    "'Singing' Road Is Driving",
    "How NASA Satellites Are Helping",
    "Sneaky Dog Rules",
    "The World's Most Dangerous Path",
    "Archaeo-Tourists Mob",
    "Florida Python Challenge",
    "Nigel, The Lonely Seabird",
    "Spanish Scrapyard Owner",
    "'Harvey The Hurricane Hawk'",
    "Student Flees Wildfire On Bike",
    "Right Whales Could Face",
    "Sea Turtle Named 'Bank'",
    "To Save Elephants, New York",
    "Deer Rescued After",
    "More Americans Embracing POMO",
    "Top 10 Foods on British Menus",
    "The Migration Arrives In Kenya",
    "Mexico Makes A 'Risky'",
    "'Clash Of Clans' Company",
    # HT21-HT40: added to enlarge the pool, same filters and selection criteria.
    "A Museum Dedicated To Disgusting Food",
    "Chinese Space Station, Adrift",
    "This Is The Man To Blame For The Term",
    "Ready Or Not, Rockefeller Center",
    "Canadian Couple Ends Epic Custody Battle",
    "Diner Appears To Put Hair In Own Food",
    "Samsung Plant Catches Fire",
    "A Delaware-Sized Iceberg",
    "Apple Says Initial Quantities Of iPhone 7 Plus",
    "Kayaker Films Heart-Stopping Moment",
    "Astronomers Have Detected Clouds Of Water",
    "Joey Chestnut Reclaims Top Dog Title",
    "Hermit Meets 21st Century",
    "SF Zoo Celebrates Birthday",
    "This Astronaut Is Going To Run The London Marathon",
    "Toyota Makes Major Investment In Artificial Intelligence",
    "Grateful Penguin Always Comes Back",
    "Netflix Gained 3.6 Million",
    "Gray Wolf Possibly Spotted In California",
    "Ash, Dust From 1912 Novarupta",
]

PUNCTUATION = {
    "‘": "'", "’": "'", "“": '"', "”": '"', "—": " - ",
}


def normalize(text: str) -> str:
    for old, new in PUNCTUATION.items():
        text = text.replace(old, new)
    return " ".join(text.split())


def find_json() -> Path:
    local = sorted(DATA_DIR.glob("News_Category_Dataset_v*.json"))
    if local:
        return local[-1]
    import kagglehub

    downloaded = Path(kagglehub.dataset_download(DATASET_HANDLE))
    files = sorted(downloaded.rglob("News_Category_Dataset_v*.json"))
    if not files:
        raise RuntimeError(f"No News_Category_Dataset JSON found in '{DATASET_HANDLE}'")
    return files[-1]


def passes_filters(row: dict) -> bool:
    if row["category"] not in NEUTRAL_CATEGORIES:
        return False
    headline, lead = row["headline"], row["short_description"]
    n_words = len(lead.split())
    if not 18 <= n_words <= 60:
        return False
    if not re.search(r"[.\"”]\s*$", lead) or lead.startswith("By "):
        return False
    if EXCLUDE_WORDS.search(headline + " " + lead) or LISTICLE.search(headline):
        return False
    return True


def main() -> Path:
    output_path = DATA_DIR / OUTPUT_NAME
    source = find_json()
    with source.open(encoding="utf-8") as f:
        rows = [json.loads(line) for line in f]

    candidates = [r for r in rows if passes_filters(r)]
    print(f"{len(rows)} articles -> {len(candidates)} after filtering")

    selected = []
    for prefix in SELECTED_HEADLINES:
        matches = [r for r in rows if normalize(r["headline"]).startswith(prefix)]
        if not matches:
            raise RuntimeError(f"Selected headline not found: {prefix}")
        selected.append(matches[0])

    with output_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["id", "category", "date", "headline", "lead", "words_total", "source_url"])
        for i, r in enumerate(selected, 1):
            headline, lead = normalize(r["headline"]), normalize(r["short_description"])
            writer.writerow([
                f"HT{i:02d}", r["category"], r["date"], headline, lead,
                len((headline + " " + lead).split()), r["link"],
            ])

    print(f"Wrote {len(selected)} items to {output_path.name}")
    return output_path


if __name__ == "__main__":
    main()
