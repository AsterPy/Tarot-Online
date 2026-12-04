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

MAX_DAILY_QUESTIONS = 3
daily_ip_limits = {}

def get_cookie_count(request: Request, today_str: str) -> int:
    raw = request.cookies.get("tarot_daily_limit", "")
    if ":" in raw:
        saved_date, count_str = raw.split(":", 1)
        if saved_date == today_str and count_str.isdigit():
            return int(count_str)
    elif raw == today_str:
        return 1
    return 0

def get_ip_count(client_ip: str, today_str: str) -> int:
    entry = daily_ip_limits.get(client_ip)
    if entry and entry["date"] == today_str:
        return entry["count"]
    return 0

def get_client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


@router.get("/onlain-tarolog", response_class=HTMLResponse)
async def tarolog_page(request: Request):
    today_str = datetime.now().strftime("%Y-%m-%d")
    client_ip = get_client_ip(request)
    used = max(get_cookie_count(request, today_str), get_ip_count(client_ip, today_str))
    remaining = max(0, MAX_DAILY_QUESTIONS - used)
    return templates.TemplateResponse(
        "onlain_tarolog.html",
        {"request": request, "remaining_questions": remaining}
    )

@router.post("/onlain-tarolog", response_class=HTMLResponse)
async def ask_tarot(request: Request, question: str = Form(...)):
    today_str = datetime.now().strftime("%Y-%m-%d")
    client_ip = get_client_ip(request)
    used_count = max(get_cookie_count(request, today_str), get_ip_count(client_ip, today_str))

    if used_count >= MAX_DAILY_QUESTIONS:
        return templates.TemplateResponse(
            "onlain_tarolog.html",
            {
                "request": request,
                "limit_reached": True,
                "remaining_questions": 0,
                "error_message": f"Ви вже використали усі {MAX_DAILY_QUESTIONS} запитання на сьогодні. Карти радять осмислити отримані відповіді до завтра."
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

    if await request.is_disconnected():
        print("Клієнт відключився до отримання відповіді — ліміт не списано.")
        return HTMLResponse("", status_code=499)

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

    new_count = used_count + 1
    remaining = MAX_DAILY_QUESTIONS - new_count
    daily_ip_limits[client_ip] = {"date": today_str, "count": new_count}
    reading_html = markdown.markdown(raw_reading)

    response = templates.TemplateResponse(
        "onlain_tarolog.html", 
        {
            "request": request, 
            "question": question, 
            "reading": reading_html,
            "cards": cards_data,
            "remaining_questions": remaining,
        }
    )
    response.set_cookie(
        key="tarot_daily_limit",
        value=f"{today_str}:{new_count}",
        max_age=86400,
        httponly=True,
        samesite="lax",
    )
    return response