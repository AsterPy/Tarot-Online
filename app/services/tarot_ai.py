import os
from dotenv import load_dotenv
from google import genai
from google.genai import types, errors
import asyncio

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    raise ValueError("GEMINI_API_KEY не знайдено в змінних оточення!")

client = genai.Client(
    api_key=API_KEY,
    http_options=types.HttpOptions(
        timeout=12_000, 
        retry_options=types.HttpRetryOptions(attempts=1), 
    ),
)

MODELS_PRIORITY = [
    "gemini-3.5-flash-lite",  
    "gemini-3.1-flash-lite",  
    "gemini-3.8-flash",        
    "gemini-3.6-flash",        
    "gemini-4-hydrogen",      
    "gemini-3-flash-preview",  
]

SYSTEM_INSTRUCTION = """
Ти — досвідчений, мудрий та емпатичний таролог.
Твоє завдання — тлумачити розклад із 3 карт Таро на запитання користувача.
Правила:
1. Відповідай виключно українською мовою.
2. Будь тактовним і надихаючим, уникай фаталізму чи залякувань.
3. Структура відповіді:
   - Коротке тлумачення кожної карти в її ролі.
   - Загальний зв'язок: як карти взаємодіють між собою в контексті ситуації запитувача.
   - Підсумкова порада від Таро.
4. Не використовуй стікери.
5. Не використовуй номерацію. І ліній.
6. Можеш використовувати h3
"""

async def generate_tarot_reading(question: str, cards: list[dict]) -> str:
    cards_description = "\n".join([
        f"- {c['title']} ({c['role']}): {c['card']['name_ua']} ({c['position']}). Базове значення: {c['meaning']}"
        for c in cards
    ])

    prompt = f"""
    Запитання користувача: "{question}"
    
    Випали 3 карти Таро:
    {cards_description}
    
    Зроби цілісне, глибоке та зв'язне тлумачення цього розкладу. Поясни, як ці карти відповідають на ситуацію людини, і дай ясний підсумок та пораду.
    """

    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_INSTRUCTION,
        temperature=0.7,
        max_output_tokens=1500,
        thinking_config=types.ThinkingConfig(thinking_budget=0),
    )

    last_error = None

    for model_name in MODELS_PRIORITY:
        try:
            print(f"НУ ДАВАЙ {model_name}")
            response = await asyncio.wait_for(
                client.aio.models.generate_content(
                    model=model_name,
                    contents=prompt,
                    config=config,
                ),
                timeout=15.0,
            )
            if response.text and response.text.strip():
                return response.text
            else:
                print(f"Модель {model_name} повернула порожній текст")
                continue
        except asyncio.TimeoutError:
            print(f"⏱ Модель {model_name} не відповіла за 15с. Перемикаємось на наступну...")
            continue
        except errors.APIError as e:
            print(f"Модель {model_name} тимчасово недоступна ({e.code}: {e.message}). Перемикаємось на наступну...")
            last_error = e
            continue
        except Exception as e:
            print(f"❌ Мережева або несподівана помилка з {model_name}: {e}")
            last_error = e
            continue

    print("❌ Усі доступні моделі не змогли відповісти.")
    return None 