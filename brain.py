import json
import requests
import re

MEMORY = "sr_memory.json"
HEADERS = {"User-Agent": "SR-AI/1.0 (learning assistant)"}

def load_memory():
    try:
        with open(MEMORY, encoding="utf-8") as f:
            return json.load(f)
    except:
        return {}

def save_memory(data):
    with open(MEMORY, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def search_wikipedia(q, lang):
    url = f"https://{lang}.wikipedia.org/w/api.php"

    r = requests.get(url, params={
        "action": "query",
        "list": "search",
        "srsearch": q,
        "format": "json"
    }, headers=HEADERS, timeout=20)
    r.raise_for_status()

    results = r.json().get("query", {}).get("search", [])
    if not results:
        return None

    page = results[0]
    pageid = page["pageid"]

    r = requests.get(url, params={
        "action": "query",
        "pageids": pageid,
        "prop": "extracts",
        "explaintext": 1,
        "exintro": 1,
        "format": "json"
    }, headers=HEADERS, timeout=20)
    r.raise_for_status()

    extract = r.json()["query"]["pages"][str(pageid)].get("extract", "")
    related = [x["title"] for x in results[1:5]]

    if not extract:
        return None

    link = f"https://{lang}.wikipedia.org/?curid={pageid}"

    return (
        page["title"] + "\n\n" +
        extract[:2500] +
        "\n\nसंबंधित विषय: " + ", ".join(related) +
        "\n\nस्रोत: Wikipedia\n" + link
    )

def reply(q):
    q = q.strip()
    low = q.lower()
    data = load_memory()

    if not q:
        return "अपना सवाल पूछो।"

    if "मेरा नाम क्या" in q or "mera naam kya" in low:
        return "तुम्हारा नाम " + data.get("name", "अभी मुझे नहीं पता") + " है।"

    if "मेरा नाम" in q or "mera naam" in low:
        name = re.split(r"मेरा नाम|mera naam", q, flags=re.I)[-1]
        name = name.strip(" हैहैं .,!।")
        if name:
            data["name"] = name
            save_memory(data)
            return "ठीक है! तुम्हारा नाम याद रख लिया: " + name

    if "तुम्हारा नाम" in q or "tumhara naam" in low:
        return "मेरा नाम SR AI है।"

    if any(x in low for x in ["hello", "hi", "नमस्ते", "नमस्कार"]):
        return "नमस्ते! मैं SR AI हूँ। मुझसे कुछ भी पूछो।"

    try:
        lang = "hi" if any('\u0900' <= c <= '\u097f' for c in q) else "en"
        result = search_wikipedia(q, lang)

        if not result:
            other = "en" if lang == "hi" else "hi"
            result = search_wikipedia(q, other)

        return result or "इस सवाल पर जानकारी नहीं मिली। दूसरा सवाल पूछकर देखो।"

    except requests.exceptions.RequestException:
        return "इंटरनेट कनेक्शन में परेशानी है। फिर कोशिश करो।"
    except Exception:
        return "अभी जवाब तैयार नहीं हो पाया।"

