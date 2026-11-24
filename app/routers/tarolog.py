from fastapi import APIRouter, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import markdown 
import random
from app.core.data_loader import load_tarot_cards
from app.services.tarot_ai import generate_tarot_reading

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

tarot_data, _ = load_tarot_cards()

@router.get("/onlain-tarolog", response_class=HTMLResponse)
async def tarolog_page(request: Request):
    """Відображення сторінки онлайн-таролога."""
    return templates.TemplateResponse("onlain_tarolog.html", {"request": request})


@router.post("/onlain-tarolog", response_class=HTMLResponse)
async def ask_tarot(request: Request, question: str = Form(...)):
    # 1. Обираємо 3 унікальні випадкові карти з колоди
    drawn_cards = random.sample(tarot_data, 3)

    roles = [
        {"title": "Карта 1", "role": "Суть ситуації / Витоки"},
        {"title": "Карта 2", "role": "Поточний вплив / Виклик"},
        {"title": "Карта 3", "role": "Розвиток подій / Порада"},
    ]

    cards_data = []
    for i, card in enumerate(drawn_cards):
        is_reversed = random.random() < 0.25
        card_position = "Перевернуте положення" if is_reversed else "Пряме положення"
        card_meaning = card["meanings"]["reversed"] if is_reversed else card["meanings"]["upright"]

        cards_data.append({
            "card": card,
            "title": roles[i]["title"],
            "role": roles[i]["role"],
            "position": card_position,
            "is_reversed": is_reversed,
            "meaning": card_meaning,
        })

    # 2. Генеруємо аналіз 3 карт у Gemini
    raw_reading = await generate_tarot_reading(
        question=question,
        cards=cards_data,
    )

    reading_html = markdown.markdown(raw_reading)

    return templates.TemplateResponse(
        "onlain_tarolog.html", 
        {
            "request": request, 
            "question": question, 
            "reading": reading_html,
            "cards": cards_data,
        }
    )