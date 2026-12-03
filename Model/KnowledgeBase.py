import json
import re
from pathlib import Path

import numpy as np

from Model.PrompToVector import text_to_vector, texts_to_vectors


class KnowledgeBase:
    DB_DIR = Path(__file__).parent.parent / "DB"
    INDEX_FILE = DB_DIR / "KnowledgeIndex.npz"
    RECORDS_FILE = DB_DIR / "KnowledgeRecords.json"

    @staticmethod
    def _normalize_value(value):
        if isinstance(value, str):
            return " ".join(value.replace("__", " ").split()).strip()
        if isinstance(value, dict):
            return {
                str(key).strip(): KnowledgeBase._normalize_value(item)
                for key, item in value.items()
            }
        return value

    @classmethod
    def _normalize_record(cls, item, source):
        text = cls._normalize_value(str(item.get("text", "")))
        metadata = cls._normalize_value(item.get("metadata") or {})
        if not text or re.search(r"\bnan\b", text, re.IGNORECASE):
            return None
        if any(
            isinstance(value, str) and re.fullmatch(r"nan", value, re.IGNORECASE)
            for value in metadata.values()
        ):
            return None
        return {"text": text, "metadata": metadata, "source": source}

    @classmethod
    def is_indexed(cls) -> bool:
        return cls.INDEX_FILE.exists() and cls.RECORDS_FILE.exists()

    @classmethod
    def build(cls, dataset_files: list[Path]) -> int:
        records = []
        seen = set()

        for dataset_file in dataset_files:
            with dataset_file.open("r", encoding="utf-8") as file:
                data = json.load(file)

            for item in data:
                record = cls._normalize_record(item, dataset_file.name)
                if record is None or record["text"] in seen:
                    continue

                seen.add(record["text"])
                records.append(record)

        if not records:
            raise ValueError("No complete, non-duplicate knowledge records were found.")

        vectors = np.asarray(
            texts_to_vectors([record["text"] for record in records]),
            dtype=np.float32
        )
        cls.DB_DIR.mkdir(parents=True, exist_ok=True)
        index_tmp = cls.INDEX_FILE.with_suffix(".tmp.npz")
        records_tmp = cls.RECORDS_FILE.with_suffix(".json.tmp")
        np.savez_compressed(index_tmp, embeddings=vectors)
        records_tmp.write_text(
            json.dumps(records, ensure_ascii=False, indent=2),
            encoding="utf-8"
        )
        index_tmp.replace(cls.INDEX_FILE)
        records_tmp.replace(cls.RECORDS_FILE)
        return len(records)

    @classmethod
    def search(cls, query: str, limit: int = 3, threshold: float = 0.45):
        if not cls.is_indexed():
            return []

        with np.load(cls.INDEX_FILE) as index:
            embeddings = index["embeddings"]

        records = json.loads(cls.RECORDS_FILE.read_text(encoding="utf-8"))
        query_vector = np.asarray(text_to_vector(query), dtype=np.float32)
        query_norm = np.linalg.norm(query_vector)
        if query_norm == 0:
            return []
        query_vector /= query_norm
        scores = embeddings @ query_vector
        best_indexes = np.argsort(scores)[::-1]

        results = []
        for index in best_indexes:
            score = float(scores[index])
            if score < threshold:
                break
            results.append({
                "text": records[index]["text"],
                "metadata": records[index]["metadata"],
                "source": records[index]["source"],
                "score": score,
            })
            if len(results) == limit:
                break

        return results
