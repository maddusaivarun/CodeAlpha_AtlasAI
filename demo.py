"""Public application. User state stays in the browser."""
import os
from aiohttp import web, ClientSession, ClientTimeout


async def home(request):
    return web.FileResponse("demo.html", headers={
        "Cache-Control": "no-cache",
        "Referrer-Policy": "no-referrer",
        "X-Content-Type-Options": "nosniff",
        "X-Frame-Options": "DENY",
    })


app = web.Application(client_max_size=4096)
app.router.add_get("/", home)

if __name__ == "__main__":
    web.run_app(app, host="0.0.0.0", port=int(os.getenv("PORT", "10000")), access_log=None)
