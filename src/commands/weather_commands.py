import urllib.request
import json


def get_weather(city: str = "Irving") -> str:
    try:
        city_encoded = city.replace(" ", "+")
        url = f"https://wttr.in/{city_encoded}?format=j1"
        with urllib.request.urlopen(url, timeout=5) as response:
            data = json.loads(response.read().decode())

        current = data["current_condition"][0]
        temp_f = current["temp_F"]
        desc = current["weatherDesc"][0]["value"]
        feels_like = current["FeelsLikeF"]

        return (
            f"Current weather in {city}: {desc}, "
            f"{temp_f} degrees Fahrenheit, "
            f"feels like {feels_like} degrees."
        )
    except Exception:
        return "Sorry, I could not get the weather right now."