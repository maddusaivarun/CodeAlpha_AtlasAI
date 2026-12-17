import os
from aiohttp import web

async def home(request):
    return web.FileResponse("demo.html")


from chatbot import get_reply, normalize


async def calculate(request):
    data = await request.json()
    message = data.get("message", "") if isinstance(data, dict) else ""
    if not isinstance(message, str) or not message.strip():
        raise web.HTTPBadRequest(text="Enter a message.")
    message = normalize(message)
    return web.json_response({"reply": get_reply(message), "finished": message == "bye"})


if __name__ == "__main__":
    app = web.Application(client_max_size=8192)
    app.router.add_get("/", home)
    app.router.add_post("/calculate", calculate)
    web.run_app(app, host="0.0.0.0", port=int(os.getenv("PORT", "10000")), access_log=None)
