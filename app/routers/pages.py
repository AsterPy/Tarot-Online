from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

@router.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@router.get("/blog", response_class=HTMLResponse)
async def blog(request: Request):
    return templates.TemplateResponse("blog.html", {"request": request})

@router.get("/faq", response_class=HTMLResponse)
async def faq(request: Request):
    return RedirectResponse(url="/blog", status_code=301)

@router.get("/shcho-take-karty-taro", response_class=HTMLResponse)
async def shcho_take(request: Request):
    return templates.TemplateResponse("shcho-take-karty-taro.html", {"request": request})

@router.get("/yak-robyty-rozklad-taro", response_class=HTMLResponse)
async def how_to(request: Request):
    return templates.TemplateResponse("yak-robyty-rozklad-taro.html", {"request": request})

@router.get("/yak-robyty-rozklad-z-tarologom-onlain", response_class=HTMLResponse)
async def how_to_tarolog(request: Request):
    return templates.TemplateResponse("yak-robyty-rozklad-z-tarologom-onlain.html", {"request": request})

@router.get("/pryame-polozhennia-karty-taro", response_class=HTMLResponse)
async def upright(request: Request):
    return templates.TemplateResponse("pryame-polozhennia-karty-taro.html", {"request": request})

@router.get("/perevernute-polozhennia-karty-taro", response_class=HTMLResponse)
async def reversed_(request: Request):
    return templates.TemplateResponse("perevernute-polozhennia-karty-taro.html", {"request": request})

@router.get("/karty-taro-i-kokhannia", response_class=HTMLResponse)
async def love(request: Request):
    return templates.TemplateResponse("karty-taro-i-kokhannia.html", {"request": request})

@router.get("/gadannia-tak-chy-ni-taro", response_class=HTMLResponse)
async def yes_or_no(request: Request):
    return templates.TemplateResponse("gadannia-tak-chy-ni-taro.html", {"request": request})

@router.get("/taro-kariera-finansy", response_class=HTMLResponse)
async def career(request: Request):
    return templates.TemplateResponse("taro-kariera-finansy.html", {"request": request})

@router.get("/taro-pomylky", response_class=HTMLResponse)
async def mistakes(request: Request):
    return templates.TemplateResponse("taro-pomylky.html", {"request": request})

@router.get("/traktuvannya-symvoliv-taro", response_class=HTMLResponse)
async def symbols(request: Request):
    return templates.TemplateResponse("traktuvannya-symvoliv-taro.html", {"request": request})
