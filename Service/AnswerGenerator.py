from collections.abc import Mapping, Sequence


class AnswerGenerator:
    """Turn one or more retrieved records into a concise conversational answer."""

    @staticmethod
    def clarify(question: str) -> str | None:
        normalized = question.lower()

        fertilizer_words = ("fertilizer", "fertiliser", "manure", "nutrient")
        if any(word in normalized for word in fertilizer_words):
            if not any(
                crop in normalized
                for crop in (
                    "rice", "paddy", "maize", "corn", "wheat", "potato",
                    "cotton", "sugarcane", "millet", "chickpea", "lentil",
                    "banana", "grape", "apple", "mango",
                )
            ):
                return "Which crop are you growing? Please provide its name."
            if "soil" not in normalized and not any(
                soil in normalized
                for soil in ("sandy", "loamy", "clayey", "silt", "black", "red")
            ):
                return "What type of soil do you have (for example, sandy, loamy, or clayey)?"

        weather_words = ("weather", "rain", "rainfall", "temperature", "forecast")
        if any(word in normalized for word in weather_words):
            if not any(
                location_word in normalized
                for location_word in (" in ", " at ", " near ", "city", "country")
            ):
                return "Which city or location should I use for the weather information?"

        return None

    @staticmethod
    def generate(results: Sequence[Mapping]) -> str | None:
        if not results:
            return None

        records = []
        seen = set()
        for result in results:
            text = str(result.get("text", "")).strip()
            if text and text not in seen:
                records.append(result)
                seen.add(text)

        if not records:
            return None

        record_type = str(records[0].get("metadata", {}).get("type", "")).lower()
        if record_type == "fertilizer":
            lead = "Based on the available fertilizer records:"
        elif record_type == "soil":
            lead = "Based on the available soil records:"
        elif record_type == "weather":
            lead = "Based on the available weather records:"
        else:
            lead = "I found these relevant agriculture records:"

        details = "\n".join(f"- {record['text']}" for record in records[:3])
        if len(records) > 1:
            return f"{lead}\n{details}\nThese are the closest matching records; results may vary with local conditions."
        return f"{lead}\n{details}"
