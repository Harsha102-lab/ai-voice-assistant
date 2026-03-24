import webbrowser
import urllib.parse


def open_website(url: str) -> str:
    if not url:
        return "I didn't get the website URL."
    if not url.startswith("http://") and not url.startswith("https://"):
        url = "https://" + url
    webbrowser.open(url)
    return f"Opening {url}."


def google_search(query: str) -> str:
    if not query:
        return "What should I search for?"
    encoded = urllib.parse.urlencode({"q": query})
    url = f"https://www.google.com/search?{encoded}"
    webbrowser.open(url)
    return f"Searching Google for {query}."