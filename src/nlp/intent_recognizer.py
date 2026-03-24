from dataclasses import dataclass
from typing import Dict, Any


@dataclass
class Intent:
    name: str
    data: Dict[str, Any]


class IntentRecognizer:
    def recognize(self, text: str) -> Intent:
        normalized = text.strip().lower()

        if not normalized:
            return Intent(name="empty", data={})

        if "hello" in normalized or "hi" in normalized:
            return Intent(name="greet", data={})

        if "who are you" in normalized:
            return Intent(name="about_assistant", data={})

        if "time" in normalized:
            return Intent(name="get_time", data={})

        if "date" in normalized or "day" in normalized:
            return Intent(name="get_date", data={})

        if "joke" in normalized:
            return Intent(name="tell_joke", data={})

        if "weather" in normalized:
            city = "Irving"
            if " in " in normalized:
                city = normalized.split(" in ", 1)[1].strip()
            return Intent(name="get_weather", data={"city": city})

        if "notepad" in normalized:
            return Intent(name="open_notepad", data={})

        if "calculator" in normalized:
            return Intent(name="open_calculator", data={})

        if normalized.startswith("open "):
            url = normalized.replace("open", "", 1).strip()
            return Intent(name="open_website", data={"url": url})

        if normalized.startswith("search ") or normalized.startswith("google "):
            parts = normalized.split(" ", 1)
            query = parts[1] if len(parts) > 1 else ""
            return Intent(name="google_search", data={"query": query})

        return Intent(name="echo", data={"text": text})