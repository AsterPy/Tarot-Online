import random
from datetime import date

from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse, Response
from fastapi.templating import Jinja2Templates

from app.core.data_loader import load_tarot_cards

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

tarot_data, cards_by_slug = load_tarot_cards()

SUIT_META = {
    "arcan": {
        "title": "Інші Старші Аркани",
        "all_label": "Усі Старші Аркани",
        "anchor": "arcan",
    },
    "wands": {
        "title": "Інші карти масті Жезлів",
        "all_label": "Усі карти масті Жезлів",
        "anchor": "wands",
    },
    "cups": {
        "title": "Інші карти масті Кубків",
        "all_label": "Усі карти масті Кубків",
        "anchor": "cups",
    },
    "swords": {
        "title": "Інші карти масті Мечів",
        "all_label": "Усі карти масті Мечів",
        "anchor": "swords",
    },
    "pentacles": {
        "title": "Інші карти масті Пентаклів",
        "all_label": "Усі карти масті Пентаклів",
        "anchor": "pentacles",
    },
}

ordered_cards = sorted(tarot_data, key=lambda c: c.get("id", 0))
card_index_by_slug = {c["slug"]: i for i, c in enumerate(ordered_cards)}
cards_by_suit = {key: [] for key in SUIT_META}
for _card in ordered_cards:
    _suit = _card.get("suit") or "arcan"
    cards_by_suit.setdefault(_suit, []).append(_card)

@router.get("/taro-online", response_class=HTMLResponse)
async def taro(request: Request):
    return templates.TemplateResponse("taro.html", {
        "request": request,
        "cards": ordered_cards
    })

@router.get("/taro-meaning", response_class=HTMLResponse)
async def about(request: Request):
    categories = { "arcan": [c for c in tarot_data if 0 <= c.get("id", -1) <= 21],
    "wands": [c for c in tarot_data if c.get("suit") == "wands"], 
    "cups": [c for c in tarot_data if c.get("suit") == "cups"], 
    "swords": [c for c in tarot_data if c.get("suit") == "swords"], 
    "pentacles": [c for c in tarot_data if c.get("suit") == "pentacles"] 
} 
    return templates.TemplateResponse("about.html", {"request": request, "categories": categories})

@router.get("/taro-yes-or-no", response_class=HTMLResponse)
async def yes_no(request: Request):
    return templates.TemplateResponse("yes_no.html", {
        "request": request,
        "cards": ordered_cards
    })

@router.get("/taro-love", response_class=HTMLResponse)
async def taro_love(request: Request):
    return templates.TemplateResponse("taro_love.html", {
        "request": request,
        "cards": ordered_cards
    })

@router.get("/taro-career", response_class=HTMLResponse)
async def taro_career(request: Request):
    return templates.TemplateResponse("taro_career.html", {
        "request": request,
        "cards": ordered_cards
    })

@router.get("/taro-astrology", response_class=HTMLResponse)
async def taro_astrology(request: Request):
    return templates.TemplateResponse("taro_astrology.html", {
        "request": request,
        "cards": ordered_cards
    })


@router.get("/api/card/{card_slug}")
async def card_api(card_slug: str):
    card = cards_by_slug.get(card_slug)
    if not card:
        raise HTTPException(status_code=404, detail="Card not found")

    return JSONResponse(
        content={
            "slug": card["slug"],
            "name": card["name"],
            "name_ua": card["name_ua"],
            "image": f"/static{card['image']}",
            "upright": card["meanings"]["upright"],
            "reversed": card["meanings"]["reversed"],
            "love": card.get("love", ""),
            "work": card.get("work", ""),
            "astrology": card.get("astrology", ""),
            "yes_no": card.get("yes_no", ""),
        },
        headers={
            "Cache-Control": "public, max-age=86400, s-maxage=86400",
            "X-Robots-Tag": "noindex",
        },
    )

def build_card_meta_description(card: dict) -> str:
    name_ua = card["name_ua"]
    about_raw = card.get("about", "").strip()
    if about_raw.startswith(("—", "-", "–")):
        about_raw = about_raw.lstrip("—-– ").strip()
    first_sentence = about_raw.split(".")[0].strip()
    if first_sentence:
        base = f"{name_ua}: {first_sentence}."
    else:
        keywords = ", ".join(card.get("keywords", [])[:4])
        base = f"Значення карти Таро {name_ua}: {keywords}."
    suffix = " Пряме і перевернуте положення, кохання, робота, так чи ні."
    candidate = base + suffix if len(base) + len(suffix) <= 165 else base
    if len(candidate) <= 165:
        return candidate
    words = candidate[:162].rsplit(" ", 1)[0].rstrip(",;:")
    return words + "."


@router.get("/taro-card/{card_slug}", response_class=HTMLResponse)
async def card_page(request: Request, card_slug: str):
    card = cards_by_slug.get(card_slug)
    if not card:
        raise HTTPException(status_code=404, detail="Card not found")

    suit_key = card.get("suit") or "arcan"
    suit_meta = SUIT_META.get(suit_key, SUIT_META["arcan"])
    same_suit_cards = [
        c for c in cards_by_suit.get(suit_key, []) if c["slug"] != card_slug
    ]

    idx = card_index_by_slug[card_slug]
    prev_card = ordered_cards[(idx - 1) % len(ordered_cards)]
    next_card = ordered_cards[(idx + 1) % len(ordered_cards)]
    meta_description = build_card_meta_description(card)

    return templates.TemplateResponse("card.html", {
        "request": request,
        "card": card,
        "suit_meta": suit_meta,
        "same_suit_cards": same_suit_cards,
        "prev_card": prev_card,
        "next_card": next_card,
        "meta_description": meta_description,
    })

@router.get("/karta-dnya", response_class=HTMLResponse)
async def taro(request: Request):
        cards = tarot_data.copy()
        rng = random.Random(date.today().toordinal())
        card_of_day = rng.choice(cards)
        return templates.TemplateResponse("karta-dnya.html", {
             "request": request,
             "card_of_day": card_of_day
             })

CONTENT_LASTMOD = "2026-12-02"


@router.get("/sitemap.xml", response_class=Response)
async def sitemap(request: Request):
    base_url = "https://tarot-online.com.ua"
    today_lastmod = date.today().isoformat()
    static_pages = [
        "/",
        "/onlain-tarolog",
        "/taro-online",
        "/taro-meaning",
        "/karta-dnya",
        "/taro-yes-or-no",
        "/taro-love",
        "/taro-career",
        "/taro-astrology",
        "/blog",
        "/shcho-take-karty-taro",
        "/yak-robyty-rozklad-taro",
        "/yak-robyty-rozklad-z-tarologom-onlain",
        "/pryame-polozhennia-karty-taro",
        "/perevernute-polozhennia-karty-taro",
        "/gadannia-tak-chy-ni-taro",
        "/karty-taro-i-kokhannia",
        "/taro-kariera-finansy",
        "/taro-pomylky",
        "/traktuvannya-symvoliv-taro",
    ]

    urls = "".join([
        f"""
        <url>
            <loc>{base_url}{page}</loc>
            <lastmod>{today_lastmod if page == "/karta-dnya" else CONTENT_LASTMOD}</lastmod>
            <priority>0.9</priority>
            <changefreq>{"daily" if page == "/karta-dnya" else "weekly"}</changefreq>
        </url>
        """ for page in static_pages
    ])

    for card in ordered_cards:
        urls += f"""
        <url>
            <loc>{base_url}/taro-card/{card['slug']}</loc>
            <lastmod>{CONTENT_LASTMOD}</lastmod>
            <priority>0.8</priority>
            <changefreq>monthly</changefreq>
        </url>
        """

    xml_content = f"""<?xml version="1.0" encoding="UTF-8"?>
    <urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
        {urls}
    </urlset>
    """

    return Response(content=xml_content, media_type="application/xml")