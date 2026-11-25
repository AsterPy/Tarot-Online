import os
from fastapi import APIRouter, Request, Form, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import markdown 
import random
from datetime import datetime
from app.core.data_loader import load_tarot_cards
from app.services.tarot_ai import generate_tarot_reading

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

tarot_data, _ = load_tarot_cards()

@router.get("/onlain-tarolog", response_class=HTMLResponse)
async def tarolog_page(request: Request):
    """Відображення сторінки онлайн-таролога."""
    return templates.TemplateResponse("onlain_tarolog.html", {"request": request})


daily_ip_limits = {}

def get_client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"

@router.get("/reset-tarot-test")
async def reset_limits():
    """Скидає ліміти IP та видаляє куку для розробника (тільки локально)."""
    if os.getenv("RAILWAY_ENVIRONMENT"):
        raise HTTPException(status_code=404, detail="Not found")
    daily_ip_limits.clear()
    
    # Повертаємо відповідь і очищаємо куку
    response = HTMLResponse(
        "<script>localStorage.clear(); window.location.href='/onlain-tarolog';</script>"
    )
    response.delete_cookie("tarot_daily_limit")
    return response


@router.post("/onlain-tarolog", response_class=HTMLResponse)
async def ask_tarot(request: Request, question: str = Form(...)):
    today_str = datetime.now().strftime("%Y-%m-%d")
    client_ip = get_client_ip(request)
    cookie_date = request.cookies.get("tarot_daily_limit")

    if cookie_date == today_str or daily_ip_limits.get(client_ip) == today_str:
        return templates.TemplateResponse(
            "onlain_tarolog.html",
            {
                "request": request,
                "limit_reached": True,
                "error_message": "Ви вже використали своє питання на сьогодні. Карти радять осмислити отриману відповідь до завтра."
            }
        )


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

    raw_reading = await generate_tarot_reading(
        question=question,
        cards=cards_data,
    )

    if not raw_reading:
        return templates.TemplateResponse(
            "onlain_tarolog.html",
            {
                "request": request,
                "api_error": True,
                "error_message": "Таролог зараз перевантажений. Будь ласка, зачекайте хвилинку і натисніть кнопку ще раз.",
                "question": question, 
            }
        )


    reading_html = markdown.markdown(raw_reading)
    daily_ip_limits[client_ip] = today_str

    response = templates.TemplateResponse(
        "onlain_tarolog.html", 
        {
            "request": request, 
            "question": question, 
            "reading": reading_html,
            "cards": cards_data,
        }
    )
    response.set_cookie(key="tarot_daily_limit", value=today_str, max_age=86400, httponly=True, samesite="lax")
    return response