from pathlib import Path

from Model.KnowledgeBase import KnowledgeBase


DB_DIR = Path(__file__).parent / "DB"
DATASETS = [
    path
    for path in DB_DIR.glob("*_rag_ready.json")
    if path.name in {
        "crop_dataset_rag_ready.json",
        "crop_disease_rag_ready.json",
        "crop_yield_dataset_rag_ready.json",
        "fertilizer_dataset_rag_ready.json",
        "soil_dataset_rag_ready.json",
    }
]


if __name__ == "__main__":
    if not DATASETS:
        raise SystemExit("No *_rag_ready.json files were found in DB.")

    count = KnowledgeBase.build(DATASETS)
    print(f"Indexed {count} complete, unique knowledge records.")
