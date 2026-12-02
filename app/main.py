from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, PlainTextResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.middleware.gzip import GZipMiddleware

from app.routers import pages, tarot, tarolog

app = FastAPI()
app.add_middleware(GZipMiddleware, minimum_size=1000)
app.mount("/static", StaticFiles(directory="app/static", html=True), name="static")

ROBOTS_TXT = Path(__file__).resolve().parent.parent / "robots.txt"
templates = Jinja2Templates(directory="app/templates")


CANONICAL_HOST = "tarot-online.com.ua"
WWW_HOST = f"www.{CANONICAL_HOST}"
NO_CACHE_HTML_PATHS = {"/onlain-tarolog", "/karta-dnya"}


def _get_client_scheme(request: Request) -> str:
    cf_visitor = request.headers.get("cf-visitor", "")
    if '"https"' in cf_visitor:
        return "https"
    if '"http"' in cf_visitor:
        return "http"
    forwarded_proto = request.headers.get("x-forwarded-proto", "")
    if forwarded_proto:
        return forwarded_proto.split(",")[0].strip().lower()
    return request.url.scheme.lower()


@app.middleware("http")
async def add_cache_headers(request: Request, call_next):
    response = await call_next(request)
    path = request.url.path
    if path.startswith("/static/"):
        if path.endswith((".css", ".js")):
            response.headers.setdefault(
                "Cache-Control",
                "public, max-age=0, must-revalidate",
            )
        else:
            response.headers.setdefault(
                "Cache-Control",
                "public, max-age=31536000, immutable",
            )
    elif request.method == "GET" and response.status_code == 200:
        content_type = response.headers.get("content-type", "")
        if "text/html" in content_type:
            if path == "/onlain-tarolog":
                response.headers.setdefault("Cache-Control", "private, no-store")
            elif path in NO_CACHE_HTML_PATHS:
                response.headers.setdefault("Cache-Control", "no-cache")
            else:
                response.headers.setdefault(
                    "Cache-Control",
                    "public, max-age=300, s-maxage=3600",
                )
    return response


@app.middleware("http")
async def enforce_canonical_url(request: Request, call_next):
    host = request.headers.get("host", "").split(":")[0].lower()
    if host in (CANONICAL_HOST, WWW_HOST):
        scheme = _get_client_scheme(request)
        if host == WWW_HOST or scheme != "https":
            target = f"https://{CANONICAL_HOST}{request.url.path}"
            if request.url.query:
                target = f"{target}?{request.url.query}"
            return RedirectResponse(url=target, status_code=301)
    return await call_next(request)


@app.get("/robots.txt", response_class=PlainTextResponse)
async def robots_txt():
    return ROBOTS_TXT.read_text(encoding="utf-8")


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    if exc.status_code == 404:
        return templates.TemplateResponse(
            "404.html",
            {"request": request},
            status_code=404,
        )
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
    )


app.include_router(pages.router)
app.include_router(tarot.router)
app.include_router(tarolog.router)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
