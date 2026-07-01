from js import Response, fetch, Headers
import json

ADMIN_ID = 5002402843
TRIGGER_KEYWORDS = ["សួស្តី", "hello", "hi", "ជំនួយ", "help"]

ADMIN_KEYBOARD = {
    "keyboard": [
        ["➕ បន្ថែមប៊ូតុង", "🗑️ លុបប៊ូតុង"],
        ["✏️ កែប្រែប៊ូតុង", "📋 មើលប៊ូតុងទាំងអស់"],
    ],
    "resize_keyboard": True,
}


async def get_buttons(env):
    try:
        data = await env.BUTTONS.get("config")
        if data:
            return json.loads(data)
    except Exception:
        pass
    return {"វេនសម្អាតខែកក្កដា": "ℹ️ *វេនសម្អាតខែកក្កដា*\nBot នេះជួយអ្នកក្នុង group ដោយបង្ហាញ keyboard ស្វ័យប្រវត្តិ។"}


async def save_buttons(env, buttons):
    await env.BUTTONS.put("config", json.dumps(buttons, ensure_ascii=False))


async def get_state(env, user_id):
    try:
        data = await env.BUTTONS.get(f"state_{user_id}")
        if data:
            return json.loads(data)
    except Exception:
        pass
    return {"step": "idle"}


async def set_state(env, user_id, state: dict):
    await env.BUTTONS.put(f"state_{user_id}", json.dumps(state, ensure_ascii=False))


async def clear_state(env, user_id):
    await env.BUTTONS.put(f"state_{user_id}", json.dumps({"step": "idle"}))


def build_public_keyboard(buttons: dict):
    keys = list(buttons.keys())
    rows = []
    for i in range(0, len(keys), 2):
        rows.append(keys[i:i + 2])
    return {"keyboard": rows, "resize_keyboard": True, "one_time_keyboard": False}


def build_remove_keyboard(buttons: dict):
    keys = list(buttons.keys())
    rows = []
    for i in range(0, len(keys), 2):
        rows.append(keys[i:i + 2])
    rows.append(["❌ បោះបង់"])
    return {"keyboard": rows, "resize_keyboard": True, "one_time_keyboard": True}


async def send_message(token, chat_id, text, reply_markup=None, parse_mode="Markdown"):
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {"chat_id": chat_id, "text": text, "parse_mode": parse_mode}
    if reply_markup is not None:
        payload["reply_markup"] = reply_markup
    headers = Headers.new({"Content-Type": "application/json"}.items())
    resp = await fetch(url, method="POST", headers=headers, body=json.dumps(payload, ensure_ascii=False))
    data = await resp.json()
    data = data.to_py()
    if data.get("ok"):
        return data["result"]["message_id"]
    return None


async def delete_message(token, chat_id, message_id):
    url = f"https://api.telegram.org/bot{token}/deleteMessage"
    payload = {"chat_id": chat_id, "message_id": message_id}
    headers = Headers.new({"Content-Type": "application/json"}.items())
    await fetch(url, method="POST", headers=headers, body=json.dumps(payload))


async def handle_admin_private(token, chat_id, user_id, text, env):
    state = await get_state(env, user_id)
    step = state.get("step", "idle")
    buttons = await get_buttons(env)

    if text == "➕ បន្ថែមប៊ូតុង":
        await set_state(env, user_id, {"step": "add_name"})
        await send_message(token, chat_id,
            "✏️ សូមវាយ *ឈ្មោះប៊ូតុង* ដែលអ្នកចង់បន្ថែម:\n\nឧទាហរណ៍: `📅 កាលវិភាគ`",
            reply_markup={"keyboard": [["❌ បោះបង់"]], "resize_keyboard": True})
        return

    if text == "🗑️ លុបប៊ូតុង":
        if not buttons:
            await send_message(token, chat_id, "📋 មិនមានប៊ូតុងដែលត្រូវលុបទេ។", reply_markup=ADMIN_KEYBOARD)
            return
        await set_state(env, user_id, {"step": "remove_select"})
        await send_message(token, chat_id,
            "🗑️ សូមជ្រើសប៊ូតុងដែលចង់លុប:",
            reply_markup=build_remove_keyboard(buttons))
        return

    if text == "📋 មើលប៊ូតុងទាំងអស់":
        if not buttons:
            await send_message(token, chat_id, "📋 មិនទាន់មានប៊ូតុងទេ។\nប្រើ *➕ បន្ថែមប៊ូតុង* ដើម្បីបន្ថែម។", reply_markup=ADMIN_KEYBOARD)
        else:
            lines = ["📋 *ប៊ូតុងទាំងអស់:*\n"]
            for i, (name, reply) in enumerate(buttons.items(), 1):
                preview = reply[:50] + "..." if len(reply) > 50 else reply
                lines.append(f"{i}. *{name}*\n   ↳ {preview}")
            await send_message(token, chat_id, "\n".join(lines), reply_markup=ADMIN_KEYBOARD)
        return

    if text == "✏️ កែប្រែប៊ូតុង":
        if not buttons:
            await send_message(token, chat_id, "📋 មិនទាន់មានប៊ូតុងទេ។\nប្រើ *➕ បន្ថែមប៊ូតុង* ដើម្បីបន្ថែមមុន។", reply_markup=ADMIN_KEYBOARD)
            return
        await set_state(env, user_id, {"step": "edit_select"})
        await send_message(token, chat_id,
            "✏️ សូមជ្រើសប៊ូតុងដែលចង់*កែប្រែ*សារឆ្លើយតប:",
            reply_markup=build_remove_keyboard(buttons))
        return

    if text == "❌ បោះបង់":
        await clear_state(env, user_id)
        await send_message(token, chat_id, "↩️ បានបោះបង់។", reply_markup=ADMIN_KEYBOARD)
        return

    if step == "add_name":
        await set_state(env, user_id, {"step": "add_reply", "name": text})
        await send_message(token, chat_id,
            f"✅ ឈ្មោះប៊ូតុង: *{text}*\n\n✏️ ឥឡូវសូមវាយ *សារឆ្លើយតប* នៅពេល user ចុចប៊ូតុងនេះ:",
            reply_markup={"keyboard": [["❌ បោះបង់"]], "resize_keyboard": True})
        return

    if step == "add_reply":
        btn_name = state.get("name", "")
        buttons[btn_name] = text
        await save_buttons(env, buttons)
        await clear_state(env, user_id)
        await send_message(token, chat_id,
            f"🎉 បានបន្ថែមប៊ូតុង *{btn_name}* ដោយជោគជ័យ!\n\nឥឡូវ keyboard ក្នុង group មាន *{len(buttons)} ប៊ូតុង*។",
            reply_markup=ADMIN_KEYBOARD)
        return

    if step == "remove_select":
        if text in buttons:
            del buttons[text]
            await save_buttons(env, buttons)
            await clear_state(env, user_id)
            await send_message(token, chat_id,
                f"🗑️ បានលុបប៊ូតុង *{text}* ដោយជោគជ័យ!\n\nឥឡូវ keyboard ក្នុង group មាន *{len(buttons)} ប៊ូតុង*។",
                reply_markup=ADMIN_KEYBOARD)
        else:
            await send_message(token, chat_id, "❌ រកមិនឃើញប៊ូតុងនេះ។ សូមជ្រើសម្តងទៀត។",
                reply_markup=build_remove_keyboard(buttons))
        return

    if step == "edit_select":
        if text in buttons:
            current = buttons[text]
            preview = current[:100] + "..." if len(current) > 100 else current
            await set_state(env, user_id, {"step": "edit_reply", "name": text})
            await send_message(token, chat_id,
                f"✏️ ប៊ូតុង: *{text}*\n\n📄 សារបច្ចុប្បន្ន:\n_{preview}_\n\n💬 សូមវាយ *សារថ្មី* ដើម្បីជំនួស:",
                reply_markup={"keyboard": [["❌ បោះបង់"]], "resize_keyboard": True})
        else:
            await send_message(token, chat_id, "❌ រកមិនឃើញប៊ូតុងនេះ។ សូមជ្រើសម្តងទៀត។",
                reply_markup=build_remove_keyboard(buttons))
        return

    if step == "edit_reply":
        btn_name = state.get("name", "")
        if btn_name in buttons:
            buttons[btn_name] = text
            await save_buttons(env, buttons)
        await clear_state(env, user_id)
        await send_message(token, chat_id,
            f"✅ បានកែប្រែប៊ូតុង *{btn_name}* ដោយជោគជ័យ!\n\n💬 សារថ្មី:\n_{text}_",
            reply_markup=ADMIN_KEYBOARD)
        return

    await send_message(token, chat_id,
        "👑 *Admin Panel*\nអ្នកអាចគ្រប់គ្រង keyboard buttons ក្នុង group តាមរយៈ menu ខាងក្រោម:",
        reply_markup=ADMIN_KEYBOARD)


async def handle_update(update: dict, token: str, env):
    message = update.get("message") or update.get("edited_message")
    if not message:
        return

    text = (message.get("text") or "").strip()
    chat_id = message["chat"]["id"]
    chat_type = message["chat"].get("type", "")
    user_id = message["from"]["id"]

    is_private = chat_type == "private"
    is_admin = user_id == ADMIN_ID

    if is_private and is_admin:
        await handle_admin_private(token, chat_id, user_id, text, env)
        return

    if is_private and not is_admin:
        await send_message(token, chat_id, "⛔ អ្នកមិនមានសិទ្ធិប្រើ bot នេះក្នុង private chat ទេ។")
        return

    buttons = await get_buttons(env)
    keyboard = build_public_keyboard(buttons)

    if text.lower().startswith("/start"):
        if not is_admin:
            return
        start_msg_id = message.get("message_id")
        bot_msg_id = await send_message(token, chat_id,
            "👋 សូមជ្រើសរើសពី keyboard ខាងក្រោម:",
            reply_markup=keyboard)
        if start_msg_id:
            await delete_message(token, chat_id, start_msg_id)
        if bot_msg_id:
            await delete_message(token, chat_id, bot_msg_id)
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
