from js import Response, fetch, Headers
import json

TRIGGER_KEYWORDS = ["សួស្តី", "hello", "hi", "ជំនួយ", "help"]

KEYBOARD = {
    "keyboard": [["វេនសម្អាតខែកក្កដា"]],
    "resize_keyboard": True,
    "one_time_keyboard": False,
}


async def send_message(token, chat_id, text, reply_markup=None):
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "Markdown",
    }
    if reply_markup:
        payload["reply_markup"] = reply_markup

    headers = Headers.new({"Content-Type": "application/json"}.items())
    await fetch(
        url,
        method="POST",
        headers=headers,
        body=json.dumps(payload),
    )


async def handle_update(update, token):
    message = update.get("message") or update.get("edited_message")
    if not message:
        return

    text = message.get("text", "")
    chat_id = message["chat"]["id"]
    lower = text.lower().strip()

    if any(kw in lower for kw in TRIGGER_KEYWORDS):
        await send_message(
            token,
            chat_id,
            f"✅ ខ្ញុំបានឮ: *{text}*\nសូមជ្រើសរើសពី keyboard ខាងក្រោម:",
            reply_markup=KEYBOARD,
        )
    elif text == "វេនសម្អាតខែកក្កដា":
        await send_message(
            token,
            chat_id,
            "ℹ️ *វេនសម្អាតខែកក្កដា*\nBot នេះជួយអ្នកក្នុង group ដោយបង្ហាញ keyboard ស្វ័យប្រវត្តិ។",
            reply_markup=KEYBOARD,
        )
    elif lower in ["/start", "/start@" + token.split(":")[1] if ":" in token else "/start"]:
        await send_message(
            token,
            chat_id,
            "👋 សួស្តី! ខ្ញុំជា Bot របស់អ្នក។\nវាយ *សួស្តី* ឬ *hello* ដើម្បីបើក keyboard។",
            reply_markup=KEYBOARD,
        )


async def on_fetch(request, env):
    if request.method != "POST":
        return Response.new("Telegram Bot Webhook is active ✅", status=200)

    try:
        token = env.BOT_TOKEN
        body = await request.json()
        await handle_update(body.to_py(), token)
        return Response.new("OK", status=200)
    except Exception as e:
        return Response.new(f"Error: {str(e)}", status=500)
