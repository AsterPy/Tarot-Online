import json
from app.core.config import JSON_FILES
from app.utils.slugify import slugify

def load_tarot_cards():
    tarot_data = []

    for file in JSON_FILES:
        with open(file, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, dict) and "cards" in data:
                tarot_data.extend(data["cards"])
            elif isinstance(data, list):
                tarot_data.extend(data)

    for card in tarot_data:
        card["slug"] = slugify(card["name"])

    cards_by_slug = {c["slug"]: c for c in tarot_data}
    return tarot_data, cards_by_slug
