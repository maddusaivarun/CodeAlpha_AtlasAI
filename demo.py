"""Public application. User state stays in the browser."""
import os
import time
import asyncio
from collections import deque
from aiohttp import ClientError
from aiohttp import web, ClientSession, ClientTimeout


PROVIDER_KEY = os.getenv("GEMINI_API_KEY", "").strip()
requests = deque()
daily = deque()


def reserve():
    now = time.monotonic()
    for queue, window in ((requests, 60), (daily, 86400)):
        while queue and queue[0] <= now - window:
            queue.popleft()
    if len(requests) >= 6 or len(daily) >= 100:
        raise web.HTTPTooManyRequests(text="Shared quota reached. Please try again later.")
    requests.append(now)
    daily.append(now)


@web.middleware
async def errors(request, handler):
    try:
        return await handler(request)
    except (ClientError, asyncio.TimeoutError, ValueError, KeyError, TypeError, AttributeError):
        raise web.HTTPBadGateway(text="Provider unavailable. Check access and quota.")


async def home(request):
    with open("demo.html", encoding="utf8") as page:
        html = page.read().replace("const hosted=false", "const hosted=" + str(bool(PROVIDER_KEY)).lower())
    return web.Response(text=html, content_type="text/html", headers={
        "Cache-Control": "no-cache",
        "Referrer-Policy": "no-referrer",
        "X-Content-Type-Options": "nosniff",
        "X-Frame-Options": "DENY",
    })


app = web.Application(client_max_size=120000, middlewares=[errors])
app.router.add_get("/", home)

async def ask(request):
    if not PROVIDER_KEY:
        raise web.HTTPServiceUnavailable(text="Server model is not configured.")
    if request.content_type != "application/json":
        raise web.HTTPUnsupportedMediaType()
    body = await request.json()
    items = body.get("items")
    if not isinstance(items, list) or not 1 <= len(items) <= 13:
        raise web.HTTPBadRequest()
    contents = []
    for item in items:
        if not isinstance(item, dict) or item.get("role") not in ("assistant", "user") or not isinstance(item.get("content"), str):
            raise web.HTTPBadRequest()
        contents.append({"role": "user" if item["role"] == "user" else "model",
                         "parts": [{"text": item["content"]}]})
    if sum(len(item["content"]) for item in items) > 32000:
        raise web.HTTPBadRequest(text="Start a new chat or shorten your question.")
    reserve()
    payload = {"contents": contents, "generationConfig": {"maxOutputTokens": 2048}}
    payload["systemInstruction"] = {"parts": [{"text": "Answer clearly and accurately. " + str(body.get("preferences", ""))[:2000]}]}
    search = body.get("search") is True
    if search:
        payload["tools"] = [{"google_search": {}}]
        payload["systemInstruction"]["parts"][0]["text"] += " Use Google Search for this question and cite current evidence."
    model = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")
    url = "https://generativelanguage.googleapis.com/v1beta/models/" + model + ":generateContent"
    async with ClientSession(timeout=ClientTimeout(total=85), trust_env=True) as session:
        async with session.post(url, json=payload, headers={"x-goog-api-key": PROVIDER_KEY}, allow_redirects=False) as result:
            if result.status == 429:
                raise web.HTTPTooManyRequests(text="Gemini quota reached. Try again later.")
            if result.status != 200:
                raise web.HTTPBadGateway(text="Gemini unavailable. Check model access and quota.")
            data = await result.json()
    candidates = data.get("candidates") or [{}]
    parts = candidates[0].get("content", {}).get("parts", [])
    answer = "".join(part.get("text", "") for part in parts if not part.get("thought"))
    if not answer:
        raise web.HTTPBadGateway(text="No response returned. Try another question.")
    if search:
        metadata = candidates[0].get("groundingMetadata") or {}
        sources = {}
        for chunk in metadata.get("groundingChunks", []):
            source = chunk.get("web", {})
            url = source.get("uri", "")
            if url.startswith("https://"):
                sources[url] = source.get("title") or "Source"
        if sources:
            answer += "\n\nSources\n" + "\n".join(f"{title} {url}" for url, title in sources.items())
        else:
            answer = "No web sources returned. This answer is unverified.\n\n" + answer
        return web.json_response({"answer": answer, "suggestions": metadata.get("searchEntryPoint", {}).get("renderedContent", "")},
                                 headers={"Cache-Control": "no-store"})
    return web.Response(text=answer, headers={"Cache-Control": "no-store"})


app.router.add_post("/ask", ask)

if __name__ == "__main__":
    web.run_app(app, host="0.0.0.0", port=int(os.getenv("PORT", "10000")), access_log=None)
