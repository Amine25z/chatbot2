import json
from pathlib import Path


class MetaEmbed:
    DB_FILE = Path(__file__).parent.parent / "DB" / "MetaEmbed.json"

    def __init__(self, question_embedding=None, answer="", question_embedding_id=None):
        self.question_embedding = question_embedding
        self.answer = answer
        self.question_embedding_id = question_embedding_id

    @classmethod
    def get(cls, id):
        records = cls.load()

        for item in records:
            if item.question_embedding_id == id:
                return item

        return None

    @classmethod
    def load(cls):
        cls.DB_FILE.parent.mkdir(parents=True, exist_ok=True)

        if not cls.DB_FILE.exists():
            return []

        with open(cls.DB_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        return [
            cls(
                question_embedding=item["question_embedding"],
                answer=item["answer"],
                question_embedding_id=item["question_embedding_id"]
            )
            for item in data
        ]

    @classmethod
    def save(cls, obj):
        records = cls.load()

        if obj.question_embedding_id is None:
            obj.question_embedding_id = max(
                (item.question_embedding_id for item in records),
                default=0
            ) + 1
            records.append(obj)
        else:
            for index, item in enumerate(records):
                if item.question_embedding_id == obj.question_embedding_id:
                    records[index] = obj
                    break
            else:
                return False

        with open(cls.DB_FILE, "w", encoding="utf-8") as file:
            json.dump(
                [item.__dict__ for item in records],
                file,
                indent=4,
                ensure_ascii=False
            )

        return True

    @classmethod
    def delete(cls, id):
        records = cls.load()

        updated_records = [
            item for item in records
            if item.question_embedding_id != id
        ]

        if len(updated_records) == len(records):
            return False

        with open(cls.DB_FILE, "w", encoding="utf-8") as file:
            json.dump(
                [item.__dict__ for item in updated_records],
                file,
                indent=4,
                ensure_ascii=False
            )

        return True