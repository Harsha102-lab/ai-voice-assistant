from transformers import pipeline
from src.nlp.intent_recognizer import Intent


INTENT_LABELS = {
    "greet": "greeting or saying hello or hi",
    "get_time": "asking what time it is right now",
    "get_date": "asking what today's date is or what day of the week it is",
    "tell_joke": "asking for a joke or something funny or humorous",
    "get_weather": "asking about the weather or temperature outside",
    "open_notepad": "opening notepad or a text editor application",
    "open_calculator": "opening a calculator application or doing math",
    "open_website": "opening a specific website or web page",
    "google_search": "searching the internet or googling something online",
    "about_assistant": "asking who the assistant is or what it can do or its identity",
    "exit": "saying goodbye or wanting to exit or quit the application",
}

LABELS = list(INTENT_LABELS.values())
INTENT_KEYS = list(INTENT_LABELS.keys())


class AIIntentRecognizer:
    def __init__(self):
        print("Loading AI intent model... (first run may take 1-2 minutes)")
        self.classifier = pipeline(
            "zero-shot-classification",
            model="facebook/bart-large-mnli",
        )
        print("AI intent model loaded.")

    def recognize(self, text: str) -> Intent:
        if not text.strip():
            return Intent(name="empty", data={})

        normalized = text.lower().strip()

        # Rule-based pre-checks for phrases AI gets wrong
        if any(w in normalized for w in ["who are you", "what are you", "your name"]):
            return Intent(name="about_assistant", data={})

        if any(w in normalized for w in ["what day", "today's date", "what date", "what is the date"]):
            return Intent(name="get_date", data={})

        if normalized in ("hi", "hello", "hey", "good morning", "good evening", "good afternoon"):
            return Intent(name="greet", data={})

        if any(w in normalized for w in ["bye", "goodbye", "exit", "quit", "close"]):
            return Intent(name="exit", data={})

        if any(w in normalized for w in ["open notepad", "notepad"]):
            return Intent(name="open_notepad", data={})

        if any(w in normalized for w in ["open calculator", "calculator"]):
            return Intent(name="open_calculator", data={})

        # Use AI model for everything else
        result = self.classifier(text, LABELS, multi_label=False)
        top_label = result["labels"][0]
        top_score = result["scores"][0]

        print(f"[AI Intent] Text: '{text}'")
        print(f"[AI Intent] Top match: '{top_label}' (score: {top_score:.2f})")

        intent_name = INTENT_KEYS[LABELS.index(top_label)]

        data = {}

        if intent_name == "get_weather":
            city = ""
            if " in " in normalized:
                city = normalized.split(" in ", 1)[1].strip()
            elif " for " in normalized:
                city = normalized.split(" for ", 1)[1].strip()
            elif " at " in normalized:
                city = normalized.split(" at ", 1)[1].strip()
            for word in ["today", "now", "outside", "currently", "like", "?", "the"]:
                city = city.replace(word, "").strip()
            if not city:
                return Intent(name="ask_city", data={})
            data["city"] = city

        elif intent_name == "open_website":
            words = text.split()
            for word in words:
                if "." in word and not word.startswith("."):
                    data["url"] = word
                    break

        elif intent_name == "google_search":
            for prefix in ["search", "google", "look up", "find"]:
                if normalized.startswith(prefix):
                    data["query"] = normalized[len(prefix):].strip()
                    break
            if not data.get("query"):
                data["query"] = text

        elif intent_name == "echo":
            data["text"] = text

        return Intent(name=intent_name, data=data)