import random
from datetime import date

from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import HTMLResponse, Response
from fastapi.templating import Jinja2Templates

from app.core.data_loader import load_tarot_cards

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

tarot_data, cards_by_slug = load_tarot_cards()

@router.get("/taro-online", response_class=HTMLResponse)
async def taro(request: Request):
    cards = tarot_data.copy()
    random.shuffle(cards)
    return templates.TemplateResponse("taro.html", {
        "request": request,
        "cards": cards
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
    cards = tarot_data.copy()
    random.shuffle(cards)
    return templates.TemplateResponse("yes_no.html", {
        "request": request,
        "cards": cards
    })

@router.get("/taro-love", response_class=HTMLResponse)
@router.get("/taro-na-kokhannia", response_class=HTMLResponse)
async def taro_love(request: Request):
    cards = tarot_data.copy()
    random.shuffle(cards)
    return templates.TemplateResponse("taro_love.html", {
        "request": request,
        "cards": cards
    })

@router.get("/taro-career", response_class=HTMLResponse)
@router.get("/taro-work", response_class=HTMLResponse)
async def taro_career(request: Request):
    cards = tarot_data.copy()
    random.shuffle(cards)
    return templates.TemplateResponse("taro_career.html", {
        "request": request,
        "cards": cards
    })

@router.get("/taro-astrology", response_class=HTMLResponse)
async def taro_astrology(request: Request):
    cards = tarot_data.copy()
    random.shuffle(cards)
    return templates.TemplateResponse("taro_astrology.html", {
        "request": request,
        "cards": cards
    })

@router.get("/taro-card/{card_slug}", response_class=HTMLResponse)
async def card_page(request: Request, card_slug: str):
    card = cards_by_slug.get(card_slug)
    if not card:
        raise HTTPException(status_code=404, detail="Card not found")
    return templates.TemplateResponse("card.html", {
        "request": request,
        "card": card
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

@router.get("/sitemap.xml", response_class=Response)
async def sitemap(request: Request):
    base_url = "https://tarot-online.com.ua"
    lastmod = date.today().isoformat()
    static_pages = [
        "/",
        "/taro-online",
        "/taro-meaning",
        "/karta-dnya",
        "/taro-yes-or-no",
        "/taro-love",
        "/taro-career",
        "/taro-astrology",
        "/faq",
        "/shcho-take-karty-taro",
        "/yak-robyty-rozklad-taro",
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
            <lastmod>{lastmod}</lastmod>
            <priority>0.9</priority>
            <changefreq>weekly</changefreq>
        </url>
        """ for page in static_pages
    ])

    for card in tarot_data:
        urls += f"""
        <url>
            <loc>{base_url}/taro-card/{card['slug']}</loc>
            <lastmod>{lastmod}</lastmod>
            <priority>0.8</priority>
            <changefreq>monthly</changefreq>
        </url>
        """
    
    xml_content = f"""<?xml version="1.0" encoding="UTF-8"?>
    <urlset xmlns="https://www.sitemaps.org/schemas/sitemap/0.9">
        {urls}
    </urlset>
    """
    
    return Response(content=xml_content, media_type="application/xml")