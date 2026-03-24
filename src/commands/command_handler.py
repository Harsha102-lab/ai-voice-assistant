from datetime import datetime

from src.nlp.intent_recognizer import Intent
from src.commands.web_commands import open_website, google_search
from src.commands.app_commands import tell_joke, open_notepad, open_calculator
from src.commands.weather_commands import get_weather


class CommandHandler:
    def handle(self, intent: Intent) -> str:
        name = intent.name
        data = intent.data or {}

        if name == "empty":
            return "I didn't hear anything."

        if name == "greet":
            return "Hello, how can I help you?"

        if name == "about_assistant":
            return "I am your Python voice assistant, still under development."

        if name == "get_time":
            now = datetime.now().strftime("%H:%M")
            return f"The current time is {now}."

        if name == "get_date":
            today = datetime.now().strftime("%A, %B %d, %Y")
            return f"Today is {today}."

        if name == "tell_joke":
            return tell_joke()

        if name == "get_weather":
          city = data.get("city", "")
          return get_weather(city)

        if name == "ask_city":
          return "Which city would you like the weather for?"

        if name == "open_notepad":
            return open_notepad()

        if name == "open_calculator":
            return open_calculator()

        if name == "open_website":
            url = data.get("url", "")
            return open_website(url)

        if name == "google_search":
            query = data.get("query", "")
            return google_search(query)

        if name == "echo":
            return data.get("text", "")

        return "Sorry, I didn't understand that."