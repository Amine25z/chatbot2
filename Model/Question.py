import json
from pathlib import Path


class Question:
    DB_FILE = Path(__file__).parent.parent / "DB" / "Questions.json"

    def __init__(self, id=None, question=""):
        self.id = id
        self.question = question

    @classmethod
    def get(cls, id):
        for item in cls.load():
            if item.id == id:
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
                id=item["id"],
                question=item["question"]
            )
            for item in data
        ]

    @classmethod
    def save(cls, obj):
        records = cls.load()

        if obj.id is None:
            obj.id = max(
                (item.id for item in records),
                default=0
            ) + 1

            records.append(obj)

        else:
            for index, item in enumerate(records):
                if item.id == obj.id:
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
            if item.id != id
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