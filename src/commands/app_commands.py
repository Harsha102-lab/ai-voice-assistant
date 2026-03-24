import subprocess
import random


import subprocess
import random

JOKES = [
    "Why do programmers prefer dark mode? Because light attracts bugs.",
    "Why did the programmer quit his job? Because he didn't get arrays.",
    "How many programmers does it take to change a light bulb? None, that's a hardware problem.",
    "Why do Java developers wear glasses? Because they don't C sharp.",
    "A SQL query walks into a bar and asks two tables: Can I join you?",
    "Why was the JavaScript developer sad? Because he didn't know how to null his feelings.",
    "What do you call a programmer from Finland? Nerdic.",
    "Why do Python programmers prefer snake_case? Because they can't C.",
]

_last_joke_index = -1


def tell_joke() -> str:
    global _last_joke_index
    available = [i for i in range(len(JOKES)) if i != _last_joke_index]
    index = random.choice(available)
    _last_joke_index = index
    return JOKES[index]


def open_notepad() -> str:
    subprocess.Popen(["notepad.exe"])
    return "Opening Notepad."


def open_calculator() -> str:
    subprocess.Popen(["calc.exe"])
    return "Opening Calculator."