import random
from datetime import date

from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse, PlainTextResponse, Response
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


def _build_llms_txt() -> str:
    base_url = "https://tarot-online.com.ua"
    lines = [
        "# Tarot Online",
        "",
        "> Український вебсервіс безкоштовних онлайн-розкладів карт Таро, персонального онлайн-таролога та повного довідника значень усіх 78 карт класичної колоди Райдера–Вейта.",
        "",
        "Tarot Online створено як безпечний, пізнавальний інструмент для самопізнання, рефлексії та усвідомленого аналізу життєвих ситуацій. Матеріали сайту написані українською мовою, не містять фаталізму, маніпуляцій чи медичних/фінансових гарантій.",
        "",
        "## Онлайн-розклади та інструменти",
        f"- [Головна сторінка]({base_url}/): огляд усіх безкоштовних розкладів Таро, карти дня, довідника карт та блогу.",
        f"- [Таролог онлайн]({base_url}/onlain-tarolog): персональний розклад на 3 карти (суть ситуації, поточний вплив, порада) з тлумаченням під запитання користувача (до 2 розкладів на день).",
        f"- [Класичний розклад Таро на 3 карти]({base_url}/taro-online): інтерактивний розклад «Минуле — Теперішнє — Майбутнє» з прямим та перевернутим положенням.",
        f"- [Гадання «Так чи ні» онлайн]({base_url}/taro-yes-or-no): швидка відповідь однією картою Таро на конкретне запитання.",
        f"- [Карта дня на сьогодні]({base_url}/karta-dnya): щоденна карта Таро та підказка дня, що оновлюється кожного дня.",
        f"- [Таро на кохання та стосунки]({base_url}/taro-love): онлайн-розклад для аналізу почуттів, взаєморозуміння та динаміки у парі.",
        f"- [Таро на кар’єру, роботу та фінанси]({base_url}/taro-career): онлайн-розклад для професійних і фінансових питань.",
        f"- [Астрологія та символізм Таро]({base_url}/taro-astrology): розклад із акцентом на стихії, планетарні впливи та архетипи карт.",
        f"- [Значення усіх 78 карт Таро]({base_url}/taro-meaning): повний каталог Старших та Молодших Арканів за мастями.",
        "",
        "## Блог та навчальні гайди",
        f"- [Блог про карти Таро]({base_url}/blog): добірка практичних статей та інструкцій для початківців і практиків.",
        f"- [Що таке карти Таро]({base_url}/shcho-take-karty-taro): історія колоди, структура 78 карт і принципи роботи для самопізнання.",
        f"- [Як робити розклад карт Таро для початківців]({base_url}/yak-robyty-rozklad-taro): покрокова інструкція, формулювання відкритих запитань і базові схеми.",
        f"- [Як робити розклад з тарологом онлайн]({base_url}/yak-robyty-rozklad-z-tarologom-onlain): як підготуватися, поставити точне запитання та прочитати відповідь із 3 карт.",
        f"- [Пряме положення карти Таро]({base_url}/pryame-polozhennia-karty-taro): правила тлумачення прямих арканів на практичних прикладах.",
        f"- [Перевернуте положення карти Таро]({base_url}/perevernute-polozhennia-karty-taro): 4 підходи до читання перевернутих карт без страху й фаталізму.",
        f"- [Як працює гадання «Так чи ні» на Таро]({base_url}/gadannia-tak-chy-ni-taro): правила формулювання запитань та групи карт («так», «ні», «потрібен час»).",
        f"- [Карти Таро і кохання]({base_url}/karty-taro-i-kokhannia): ключові любовні аркани, схеми розкладів і приклади запитань про стосунки.",
        f"- [Карти Таро для кар’єри та фінансів]({base_url}/taro-kariera-finansy): ключові карти роботи й достатку та практичні розклади.",
        f"- [Найпоширеніші помилки при гаданні на Таро]({base_url}/taro-pomylky): 6 типових помилок новачків і чекліст перед розкладом.",
        f"- [Як правильно трактувати символи на картах Таро]({base_url}/traktuvannya-symvoliv-taro): значення кольорів, стихій, чисел і візуальних образів.",
    ]

    suit_sections = [
        ("arcan", "Старші Аркани (22 карти)"),
        ("wands", "Молодші Аркани — Жезли (14 карт)"),
        ("cups", "Молодші Аркани — Кубки (14 карт)"),
        ("swords", "Молодші Аркани — Мечі (14 карт)"),
        ("pentacles", "Молодші Аркани — Пентаклі (14 карт)"),
    ]

    for suit_key, heading in suit_sections:
        lines.extend(["", f"## {heading}"])
        for card in cards_by_suit.get(suit_key, []):
            keywords = ", ".join(card.get("keywords", [])[:4])
            lines.append(
                f"- [{card['name_ua']} ({card['name']})]({base_url}/taro-card/{card['slug']}): {keywords}."
            )

    lines.extend([
        "",
        "## Додаткова інформація",
        f"- [Карта сайту XML]({base_url}/sitemap.xml): повний список усіх 98 канонічних сторінок сайту.",
        "- Мова сайту: українська (uk-UA).",
        "- Контактна пошта: tarot.online.com.ua@gmail.com",
        "",
    ])
    return "\n".join(lines)


LLMS_TXT_CONTENT = _build_llms_txt()


@router.get("/llms.txt", response_class=PlainTextResponse)
async def llms_txt():
    return PlainTextResponse(
        content=LLMS_TXT_CONTENT,
        media_type="text/plain; charset=utf-8",
        headers={"Cache-Control": "public, max-age=3600, s-maxage=86400"},
    )
