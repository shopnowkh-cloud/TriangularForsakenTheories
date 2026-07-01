from js import Response, fetch, Headers
import json

TRIGGER_KEYWORDS = ["សួស្តី", "hello", "hi", "ជំនួយ", "help"]

DEFAULT_BUTTONS = {"វេនសម្អាតខែកក្កដា": "ℹ️ *វេនសម្អាតខែកក្កដា*\nBot នេះជួយអ្នកក្នុង group ដោយបង្ហាញ keyboard ស្វ័យប្រវត្តិ។"}


async def get_buttons(env):
    try:
        data = await env.BUTTONS.get("config")
        if data:
            return json.loads(data)
    except Exception:
        pass
    return dict(DEFAULT_BUTTONS)


async def save_buttons(env, buttons):
    await env.BUTTONS.put("config", json.dumps(buttons, ensure_ascii=False))


def build_keyboard(buttons: dict):
    keys = list(buttons.keys())
    rows = []
    for i in range(0, len(keys), 2):
        row = keys[i:i + 2]
        rows.append(row)
    return {
        "keyboard": rows,
        "resize_keyboard": True,
        "one_time_keyboard": False,
    }


async def send_message(token, chat_id, text, reply_markup=None, parse_mode="Markdown"):
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": parse_mode,
    }
    if reply_markup is not None:
        payload["reply_markup"] = reply_markup

    headers = Headers.new({"Content-Type": "application/json"}.items())
    await fetch(url, method="POST", headers=headers, body=json.dumps(payload, ensure_ascii=False))


async def handle_update(update: dict, token: str, env):
    message = update.get("message") or update.get("edited_message")
    if not message:
        return

    text = (message.get("text") or "").strip()
    chat_id = message["chat"]["id"]
    lower = text.lower()

    buttons = await get_buttons(env)
    keyboard = build_keyboard(buttons)

    if lower.startswith("/addbutton"):
        parts = text[len("/addbutton"):].strip()
        if "|" not in parts:
            await send_message(token, chat_id,
                "❌ ការប្រើ:\n`/addbutton ឈ្មោះប៊ូតុង | សារឆ្លើយតប`\n\nឧទាហរណ៍:\n`/addbutton 📅 កាលវិភាគ | នេះជាកាលវិភាគប្រចាំសប្តាហ៍`")
            return
        btn_name, btn_reply = parts.split("|", 1)
        btn_name = btn_name.strip()
        btn_reply = btn_reply.strip()
        if not btn_name or not btn_reply:
            await send_message(token, chat_id, "❌ ឈ្មោះប៊ូតុង និងសារឆ្លើយតបមិនអាចទទេបានទេ។")
            return
        buttons[btn_name] = btn_reply
        await save_buttons(env, buttons)
        new_keyboard = build_keyboard(buttons)
        await send_message(token, chat_id,
            f"✅ បានបន្ថែមប៊ូតុង: *{btn_name}*\n\nឥឡូវ keyboard មាន {len(buttons)} ប៊ូតុង។",
            reply_markup=new_keyboard)
        return

    if lower.startswith("/removebutton"):
        btn_name = text[len("/removebutton"):].strip()
        if btn_name in buttons:
            del buttons[btn_name]
            await save_buttons(env, buttons)
            new_keyboard = build_keyboard(buttons) if buttons else None
            await send_message(token, chat_id,
                f"🗑️ បានលុបប៊ូតុង: *{btn_name}*",
                reply_markup=new_keyboard)
        else:
            await send_message(token, chat_id,
                f"❌ រកមិនឃើញប៊ូតុង: *{btn_name}*\n\nប្រើ /listbuttons ដើម្បីមើលបញ្ជី។")
        return

    if lower.startswith("/listbuttons"):
        if not buttons:
            await send_message(token, chat_id, "📋 មិនមានប៊ូតុងទេ។ ប្រើ /addbutton ដើម្បីបន្ថែម។")
        else:
            lines = ["📋 *បញ្ជីប៊ូតុងទាំងអស់:*\n"]
            for i, (name, reply) in enumerate(buttons.items(), 1):
                preview = reply[:40] + "..." if len(reply) > 40 else reply
                lines.append(f"{i}. *{name}*\n   ↳ {preview}")
            await send_message(token, chat_id, "\n".join(lines), reply_markup=keyboard)
        return

    if lower.startswith("/start"):
        await send_message(token, chat_id,
            "👋 សួស្តី! ខ្ញុំជា Bot របស់អ្នក។\n"
            "វាយ *សួស្តី* ឬ *hello* ដើម្បីបើក keyboard។\n\n"
            "*Admin commands:*\n"
            "• `/addbutton ឈ្មោះ | សារ` — បន្ថែមប៊ូតុង\n"
            "• `/removebutton ឈ្មោះ` — លុបប៊ូតុង\n"
            "• `/listbuttons` — មើលបញ្ជីប៊ូតុង",
            reply_markup=keyboard)
        return

    if lower.startswith("/help"):
        await send_message(token, chat_id,
            "📖 *របៀបប្រើ Bot*\n\n"
            "*User:*\n"
            "• វាយ `សួស្តី`, `hello`, `hi` ដើម្បីបើក keyboard\n"
            "• ចុចប៊ូតុងណាមួយដើម្បីទទួលព័ត៌មាន\n\n"
            "*Admin:*\n"
            "• `/addbutton ឈ្មោះ | សារ` — បន្ថែមប៊ូតុងថ្មី\n"
            "• `/removebutton ឈ្មោះ` — លុបប៊ូតុង\n"
            "• `/listbuttons` — មើលបញ្ជីប៊ូតុងទាំងអស់",
            reply_markup=keyboard)
        return

    if any(kw in lower for kw in TRIGGER_KEYWORDS):
        await send_message(token, chat_id,
            f"✅ ខ្ញុំបានឮ: *{text}*\nសូមជ្រើសរើសពី keyboard ខាងក្រោម:",
            reply_markup=keyboard)
        return

    if text in buttons:
        await send_message(token, chat_id, buttons[text], reply_markup=keyboard)
        return


async def on_fetch(request, env):
    if request.method != "POST":
        return Response.new("Telegram Bot Webhook ✅", status=200)
    try:
        token = env.BOT_TOKEN
        body = await request.json()
        await handle_update(body.to_py(), token, env)
        return Response.new("OK", status=200)
    except Exception as e:
        return Response.new(f"Error: {str(e)}", status=500)
