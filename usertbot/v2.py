import os
import sys
import asyncio
import requests
from telethon import TelegramClient, events
from telethon.tl.types import InputMediaDice
from google import genai
from google.genai import types
import qrcode
from telethon import TelegramClient, events
from telethon.errors import (
    SessionPasswordNeededError,
    AuthKeyUnregisteredError
)
from telethon.tl.functions.photos import UploadProfilePhotoRequest
from telethon.tl.functions.account import UpdateProfileRequest
from telethon.tl.functions.users import GetFullUserRequest


# =========================================================
# SOZLAMALAR
# =========================================================

API_ID = int(os.getenv("TG_API_ID", "33816522"))
API_HASH = os.getenv("TG_API_HASH", "9a18984bc54c77889637e9ba4f2b4141")

CARD_NUMBER = os.getenv("CARD_NUMBER", "9860606743064903")
CARD_NAME = os.getenv("CARD_NAME", "MAXMUDBEK XABIBULLAYEV")

PHONE_NUMBER = os.getenv("PHONE_NUMBER", "+998333210381")

OWNER_USERNAME = os.getenv("OWNER_USERNAME", "@maxmudbek")

WEATHER_CITY = os.getenv("WEATHER_CITY", "Tashkent")

# 🧠 FREE AI — Google Gemini API
# Get a free API key from Google AI Studio and set GEMINI_API_KEY.
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "AQ.Ab8RN6JYgWaNQBKG6Als1Yq1IKOz_fh7sH5i3fZ06zo-a7ezeA")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
AI_HISTORY = {}
AI_MAX_TURNS = 8

SESSION_NAME = "userbot"


# =========================================================
# CLIENT
# =========================================================

client = TelegramClient(
    SESSION_NAME,
    API_ID,
    API_HASH
)


# =========================================================
# 💳 CARD
# =========================================================

async def show_card(chat_id):

    await client.send_message(
        chat_id,

        "╔══════════════════════════╗\n"
        "        💳 **CARD**\n"
        "╚══════════════════════════╝\n\n"
        f"💳 **{CARD_NUMBER}**\n\n"
        f"👤 **{CARD_NAME}**"
    )
@client.on(events.NewMessage(pattern=r"^\.dice ([1-6])$"))
async def dice_command(event):
    required_number = int(event.pattern_match.group(1))

    reply_message = event
    if event.reply_to_msg_id:
        reply_message = await event.get_reply_message()

    await event.delete()

    r = await reply_message.reply(
        file=InputMediaDice(emoticon="🎲")
    )

    while r.media.value != required_number:
        await r.delete()
        r = await reply_message.reply(
            file=InputMediaDice(emoticon="🎲")
        )

@client.on(events.NewMessage(pattern=r"^\.card$"))
async def card_command(event):

    await event.delete()

    await show_card(event.chat_id)




# =========================================================
# 💱 KURS
# =========================================================

async def get_currency_rates():

    try:

        response = requests.get(
            "https://open.er-api.com/v6/latest/USD",
            timeout=10
        )

        response.raise_for_status()

        data = response.json()

        rates = data["rates"]

        usd_uzs = rates["UZS"]
        eur_uzs = usd_uzs / rates["EUR"]
        rub_uzs = usd_uzs / rates["RUB"]

        return (
            "╔══════════════════════════╗\n"
            "         💱 **KURS**\n"
            "╚══════════════════════════╝\n\n"
            f"🇺🇸 **1 USD:** {usd_uzs:,.0f} UZS\n"
            f"🇪🇺 **1 EUR:** {eur_uzs:,.0f} UZS\n"
            f"🇷🇺 **1 RUB:** {rub_uzs:,.0f} UZS\n\n"
            "🔄 **Onlayn kurs**"
        )

    except Exception:

        return (
            "❌ **Kursni olishning iloji bo‘lmadi.**\n"
            "Internet aloqasini tekshiring."
        )


@client.on(events.NewMessage(pattern=r"^\.kurs$"))
async def kurs_command(event):

    await event.delete()

    message = await client.send_message(
        event.chat_id,
        "⏳ **Kurslar olinmoqda...**"
    )

    text = await get_currency_rates()

    await message.edit(text)




# =========================================================
# 🌤 WEATHER
# =========================================================

async def get_weather():

    try:

        response = requests.get(
            f"https://wttr.in/{WEATHER_CITY}?format=j1",
            timeout=10
        )

        response.raise_for_status()

        data = response.json()

        current = data["current_condition"][0]

        temperature = current["temp_C"]
        feels = current["FeelsLikeC"]
        humidity = current["humidity"]
        wind = current["windspeedKmph"]
        description = current["weatherDesc"][0]["value"]

        return (
            "╔══════════════════════════╗\n"
            "       🌤 **WEATHER**\n"
            "╚══════════════════════════╝\n\n"
            f"📍 **Shahar:** {WEATHER_CITY}\n"
            f"🌡 **Harorat:** {temperature}°C\n"
            f"🤗 **His qilinishi:** {feels}°C\n"
            f"☁️ **Holat:** {description}\n"
            f"💧 **Namlik:** {humidity}%\n"
            f"💨 **Shamol:** {wind} km/h"
        )

    except Exception:

        return (
            "❌ **Ob-havoni olishning iloji bo‘lmadi.**\n"
            "Internet aloqasini tekshiring."
        )


@client.on(events.NewMessage(pattern=r"^\.(?:weather|havo)$"))
async def weather_command(event):

    await event.delete()

    message = await client.send_message(
        event.chat_id,
        "⏳ **Ob-havo olinmoqda...**"
    )

    text = await get_weather()

    await message.edit(text)




# =========================================================
# 👤 ABOUT
# =========================================================

def about_text():

    return (
        "╔══════════════════════════╗\n"
        "        👤 **ABOUT**\n"
        "╚══════════════════════════╝\n\n"
        "✨ **USERBOT EGASI**\n\n"
        "👤 **Maxmudbek**\n"
        f"📱 **Telegram:** {OWNER_USERNAME}\n\n"
        "🤖 Shaxsiy foydalanish uchun "
        "yaratilgan UserBot."
    )


@client.on(events.NewMessage(pattern=r"^\.about$"))
async def about_command(event):

    await event.delete()

    await client.send_message(
        event.chat_id,
        about_text()
    )




# =========================================================
# 📋 MENU
# FAQAT 4 TA TUGMA
# =========================================================

@client.on(events.NewMessage(pattern=r"^\.(?:menu|help)$"))
async def menu_command(event):
    menu = (
        "╔════════════════════════════════╗\n"
        "          ⚡ **MAXBOT**\n"
        "╚════════════════════════════════╝\n\n"
        "🧠 **AI / TOOLS**\n"
        "  `.ai <savol>`\n"
        "  `.tr en <matn>`\n"
        "  `.convert 100 USD UZS`\n\n"
        "👤 **PROFILE**\n"
        "  `.profile`\n"
        "  `.info` — reply bilan\n"
        "  `.id` — reply bilan\n"
        "  `.nusxa` — reply bilan\n"
        "  `.back`\n\n"
        "💰 **FINANCE**\n"
        "  `.card`\n"
        "  `.kurs`\n\n"
        "🌍 **WORLD**\n"
        "  `.weather` / `.havo`\n\n"
        "🖥 **SYSTEM**\n"
        "  `.system`\n"
        "  `.status`\n"
        "  `.uptime`\n\n"
        "🎭 **FUN**\n"
        "  `.type <matn>`\n\n"
        "📱 `.raqam`\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━\n"
        "💡 **Menu tugmasiz ishlaydi:** "
        "bu Telegram UserBot bo‘lgani uchun inline callback "
        "tugmalarga tayanmaymiz."
    )

    try:
        await event.delete()
    except Exception:
        pass

    await client.send_message(event.chat_id, menu)


# =========================================================
# 🪞 .NUSXA
# RASM + ISM + FAMILIYA + BIO
# =========================================================

@client.on(events.NewMessage(pattern=r"^\.nusxa$"))
async def copy_profile(event):

    if not event.is_reply:

        await event.edit(
            "❌ User xabariga reply qilib `.nusxa` yozing."
        )

        return

    reply = await event.get_reply_message()
    user = await reply.get_sender()

    if not user:

        await event.edit(
            "❌ User topilmadi."
        )

        return

    await event.edit(
        "🪞 **PROFIL NUSXALANMOQDA...**"
    )

    temp_file = None

    try:

        # -------------------------------------------------
        # USER FULL INFO
        # -------------------------------------------------

        full = await client(
            GetFullUserRequest(user)
        )

        user_info = full.users[0]

        first_name = user_info.first_name or ""
        last_name = user_info.last_name or ""
        bio = user_info.about or ""

        # -------------------------------------------------
        # ISM + FAMILIYA + BIO
        # -------------------------------------------------

        await client(
            UpdateProfileRequest(
                first_name=first_name,
                last_name=last_name,
                about=bio
            )
        )

        # -------------------------------------------------
        # PROFIL RASMI
        # -------------------------------------------------

        photos = await client.get_profile_photos(
            user,
            limit=1
        )

        if photos:

            temp_file = await client.download_media(
                photos[0],
                file="profile_copy.jpg"
            )

            if temp_file:

                uploaded = await client.upload_file(
                    temp_file
                )

                await client(
                    UploadProfilePhotoRequest(
                        file=uploaded
                    )
                )

        await event.edit(
            "✅ **PROFIL NUSXALANDI!**\n\n"
            "🖼 Rasm — ✅\n"
            "👤 Ism — ✅\n"
            "📝 Bio — ✅"
        )

    except Exception as e:

        await event.edit(
            f"❌ **Xatolik:**\n`{e}`"
        )

    finally:

        if temp_file and os.path.exists(temp_file):

            try:
                os.remove(temp_file)
            except Exception:
                pass


# =========================================================
# 🔄 .BACK
# =========================================================

@client.on(events.NewMessage(pattern=r"^\.back$"))
async def back_profile(event):

    await event.delete()

    try:

        await client(
            UpdateProfileRequest(
                first_name="MAHMUDBEK",
                last_name="",
                about="Just a person"
            )
        )

        await client.send_message(
            event.chat_id,

            "╔══════════════════════════╗\n"
            "       🔄 **BACK**\n"
            "╚══════════════════════════╝\n\n"
            "👤 **MAHMUDBEK**\n"
            "📝 **Just a person**"
        )

    except Exception as e:

        await client.send_message(
            event.chat_id,
            f"❌ **Xatolik:**\n`{e}`"
        )


# =========================================================
# ⌨️ .TYPE
# =========================================================

@client.on(events.NewMessage(pattern=r"^\.type(?:\s+(.+))?$"))
async def type_text(event):

    text = event.pattern_match.group(1)

    if not text:
        await event.edit(
            "❌ Masalan: `.type Salom`"
        )
        return

    await event.delete()

    # Birinchi belgidan boshlaymiz,
    # shuning uchun bo‘sh xabar yuborilmaydi.
    current = text[0]

    message = await client.send_message(
        event.chat_id,
        current
    )

    for char in text[1:]:

        current += char

        try:
            await message.edit(current)
        except Exception:
            break

        await asyncio.sleep(0.08)
# =========================================================
# 🆔 .ID
# =========================================================

@client.on(events.NewMessage(pattern=r"^\.id$"))
async def get_id(event):

    if event.is_reply:

        reply = await event.get_reply_message()
        user = await reply.get_sender()

        if user:

            await event.edit(
                f"🆔 **USER ID:** `{user.id}`"
            )

            return

    await event.edit(
        f"💬 **CHAT ID:** `{event.chat_id}`"
    )


# =========================================================
# 👤 .INFO
# =========================================================

@client.on(events.NewMessage(pattern=r"^\.info$"))
async def user_info(event):

    if not event.is_reply:

        await event.edit(
            "❌ User xabariga reply qilib `.info` yozing."
        )

        return

    reply = await event.get_reply_message()
    user = await reply.get_sender()

    if not user:

        await event.edit(
            "❌ User topilmadi."
        )

        return

    username = (
        f"@{user.username}"
        if user.username
        else "Username yo‘q"
    )

    full_name = (
        f"{user.first_name or ''} "
        f"{user.last_name or ''}"
    ).strip()

    await event.edit(
        "╔══════════════════════════╗\n"
        "      👤 **USER INFO**\n"
        "╚══════════════════════════╝\n\n"
        f"✨ **Ism:** `{full_name}`\n"
        f"🔗 **Username:** `{username}`\n"
        f"🆔 **ID:** `{user.id}`"
    )


# =========================================================
# 📱 .RAQAM
# YASHIRIN KOMANDA
# =========================================================

@client.on(events.NewMessage(pattern=r"^\.raqam$"))
async def phone_number(event):

    await event.delete()

    await client.send_message(
        event.chat_id,
        PHONE_NUMBER
    )


# =========================================================
# 🔐 QR LOGIN
# =========================================================

async def login():

    await client.connect()

    # -----------------------------------------------------
    # Eski session ishlayotgan bo‘lsa
    # -----------------------------------------------------

    if await client.is_user_authorized():

        print("✅ Eski session orqali login qilindi.")

        return

    # -----------------------------------------------------
    # QR LOGIN
    # -----------------------------------------------------

    print()
    print("╔══════════════════════════════════╗")
    print("       📱 TELEGRAM QR LOGIN")
    print("╚══════════════════════════════════╝")
    print()
    print("Telegram telefoningizda:")
    print("Settings → Devices → Link Desktop Device")
    print()
    print("QR kod tayyorlanmoqda...")
    print()

    qr_login = await client.qr_login()

    # -----------------------------------------------------
    # QR kodni terminalga chiqarish
    # -----------------------------------------------------

    qr = qrcode.QRCode(
        border=1
    )

    qr.add_data(qr_login.url)
    qr.make(
        fit=True
    )

    qr.print_ascii(
        invert=True
    )

    print()
    print("📷 QR kodni telefoningizdagi Telegram bilan skaner qiling.")
    print()

    try:

        # Juda muhim:
        # QR skaner qilinayotgan paytda wait ishlashi kerak.

        await qr_login.wait()

    except SessionPasswordNeededError:

        print()
        print("🔐 Akkauntingizda 2FA yoqilgan.")

        password = input(
            "2FA parolingizni kiriting: "
        )

        await client.sign_in(
            password=password
        )

    print()
    print("✅ LOGIN MUVAFFAQIYATLI!")
    print()



# =========================================================
# ⚡ V2 WOW FEATURES
# =========================================================

def box(title, body):
    return (
        "╔══════════════════════════════╗\n"
        f"        {title}\n"
        "╚══════════════════════════════╝\n\n"
        f"{body}"
    )


@client.on(events.NewMessage(pattern=r"^\.commands$"))
async def commands_command(event):
    await event.edit(box(
        "⚡ COMMAND CENTER",
        "🧠 `.ai <savol>` — AI uchun hook\n"
        "🌍 `.tr <lang> <matn>` — tarjima\n"
        "💱 `.convert <sum> <from> <to>` — konvertor\n"
        "🖥 `.system` — tizim holati\n"
        "⏱ `.uptime` — bot uptime\n"
        "🎭 `.type <matn>` — live typing\n"
        "👤 `.profile` — o‘z profilingiz\n"
        "📊 `.id` / `.info` — Telegram info\n\n"
        "💡 `.menu` — asosiy panel"
    ))


@client.on(events.NewMessage(pattern=r"^\.system$"))
async def system_command(event):
    await event.delete()
    try:
        import platform
        import shutil

        load = "N/A"
        try:
            import psutil
            cpu = psutil.cpu_percent(interval=0.2)
            ram = psutil.virtual_memory().percent
            disk = psutil.disk_usage("/").percent
            load = f"CPU {cpu:.0f}%  |  RAM {ram:.0f}%  |  DISK {disk:.0f}%"
        except ImportError:
            load = "psutil o‘rnatilmagan"

        text = box(
            "🖥 SYSTEM",
            f"💻 OS: `{platform.system()} {platform.release()}`\n"
            f"🐍 Python: `{platform.python_version()}`\n"
            f"⚙️ Machine: `{platform.machine()}`\n"
            f"📊 Load: `{load}`\n"
            f"🤖 Status: `ONLINE`"
        )
        await client.send_message(event.chat_id, text)
    except Exception as e:
        await client.send_message(event.chat_id, f"❌ System xatosi: `{e}`")


@client.on(events.NewMessage(pattern=r"^\.uptime$"))
async def uptime_command(event):
    import time
    started = getattr(client, "_bot_started_at", None)
    if not started:
        await event.edit("⏱ **Uptime:** noma'lum")
        return

    seconds = int(time.time() - started)
    days, seconds = divmod(seconds, 86400)
    hours, seconds = divmod(seconds, 3600)
    minutes, seconds = divmod(seconds, 60)

    await event.edit(box(
        "⏱ UPTIME",
        f"🟢 Bot online\n\n"
        f"📅 `{days} kun`\n"
        f"⏰ `{hours:02d}:{minutes:02d}:{seconds:02d}`"
    ))


@client.on(events.NewMessage(pattern=r"^\.profile$"))
async def own_profile(event):
    await event.delete()
    try:
        me = await client.get_me()
        full = await client(GetFullUserRequest(me))
        info = full.full_user

        username = f"@{me.username}" if me.username else "yo‘q"
        name = f"{me.first_name or ''} {me.last_name or ''}".strip() or "Noma'lum"
        bio = getattr(info, "about", None) or "Bio yo‘q"

        await client.send_message(
            event.chat_id,
            box(
                "👤 MY PROFILE",
                f"✨ Ism: **{name}**\n"
                f"🔗 Username: **{username}**\n"
                f"🆔 ID: `{me.id}`\n"
                f"📝 Bio: `{bio}`"
            )
        )
    except Exception as e:
        await client.send_message(event.chat_id, f"❌ Profil xatosi: `{e}`")


@client.on(events.NewMessage(pattern=r"^\.convert(?:\s+(.+))?$"))
async def convert_command(event):
    args = event.pattern_match.group(1)

    if not args:
        await event.edit("💱 Masalan: `.convert 100 USD UZS`")
        return

    parts = args.upper().split()
    if len(parts) != 3:
        await event.edit("❌ Format: `.convert 100 USD UZS`")
        return

    try:
        amount = float(parts[0])
        base = parts[1]
        target = parts[2]

        response = requests.get(
            f"https://open.er-api.com/v6/latest/{base}",
            timeout=10
        )
        response.raise_for_status()
        rates = response.json()["rates"]

        if target not in rates:
            raise ValueError("Valyuta topilmadi")

        result = amount * rates[target]

        await event.edit(box(
            "💱 CONVERTER",
            f"💰 `{amount:g} {base}`\n\n"
            f"➡️ **{result:,.2f} {target}**\n\n"
            "🔄 Online rate"
        ))
    except Exception as e:
        await event.edit(f"❌ Konvertatsiya xatosi: `{e}`")


@client.on(events.NewMessage(pattern=r"^\.tr(?:\s+([a-zA-Z-]{2,5}(?:\|[a-zA-Z-]{2,5})?)\s+(.+))?$"))
async def translate_command(event):
    lang = event.pattern_match.group(1)
    text = event.pattern_match.group(2)

    if not lang or not text:
        await event.edit(
            "🌍 Masalan: `.tr en Salom, qalaysan?`\n"
            "Yoki aniq source bilan: `.tr uz|en Salom dunyo`"
        )
        return

    # MyMemory does not accept `auto` as the source language.
    # Default source is Uzbek; use source|target when needed.
    try:
        target = lang.lower()
        source = "uz"

        if "|" in target:
            source, target = [x.strip().lower() for x in target.split("|", 1)]

        r = requests.get(
            "https://api.mymemory.translated.net/get",
            params={"q": text, "langpair": f"{source}|{target}"},
            timeout=15
        )
        r.raise_for_status()
        data = r.json()

        translated = data.get("responseData", {}).get("translatedText", "").strip()
        if not translated:
            raise ValueError("Tarjima natijasi bo‘sh")

        # MyMemory may return an error message with HTTP 200.
        if "INVALID SOURCE LANGUAGE" in translated.upper():
            raise ValueError("Source language noto‘g‘ri")

        await event.edit(box(
            "🌍 TRANSLATOR",
            f"📝 `{text}`\n\n"
            f"➡️ **{translated}**\n\n"
            f"🎯 `{source} → {target}`"
        ))

    except Exception as e:
        await event.edit(f"❌ Tarjima xatosi: `{e}`")


# =========================================================
# 🧠 FREE AI — GEMINI
# =========================================================

def get_gemini_client():
    if not GEMINI_API_KEY:
        return None, "GEMINI_API_KEY topilmadi."
    try:
        return genai.Client(api_key=GEMINI_API_KEY), None
    except Exception as e:
        return None, str(e)


def get_available_gemini_models(client_ai):
    """Return models exposed by this API key that support generateContent."""
    models = list(client_ai.models.list())
    usable = []

    for m in models:
        name = (getattr(m, "name", "") or "").replace("models/", "")
        methods = getattr(m, "supported_actions", None)
        if methods is None:
            methods = getattr(m, "supported_generation_methods", None)

        # SDK model objects can expose methods differently across versions.
        # If the metadata does not expose them, keep common Gemini models.
        if methods:
            methods_text = " ".join(str(x) for x in methods)
            if "generateContent" not in methods_text:
                continue

        if name.startswith("gemini-"):
            usable.append(name)

    # Prefer current Flash models, then any exposed Gemini model.
    priority = [
        "gemini-2.5-flash",
        "gemini-2.5-flash-lite",
        "gemini-2.0-flash",
        "gemini-2.0-flash-lite",
        "gemini-1.5-flash",
    ]
    ordered = [x for x in priority if x in usable]
    ordered += [x for x in usable if x not in ordered]
    return ordered


async def gemini_answer(chat_id, prompt):
    client_ai, error = get_gemini_client()
    if error:
        return f"❌ **Gemini API:** `{error}`"

    history = AI_HISTORY.setdefault(chat_id, [])
    history.append({"role": "user", "text": prompt})
    history[:] = history[-AI_MAX_TURNS:]

    try:
        models = await asyncio.to_thread(get_available_gemini_models, client_ai)

        if not models:
            history.pop()
            return (
                "❌ **Gemini model topilmadi.**\n\n"
                "API key orqali ishlaydigan Gemini modeli ro‘yxatda yo‘q."
            )

        system_instruction = (
            "Sen MAXBOT ichidagi aqlli AI assistantsan. "
            "Foydalanuvchiga o‘zbek tilida, tabiiy va foydali javob ber. "
            "Savol boshqa tilda bo‘lsa, o‘sha tilga mos javob ber."
        )

        # Build one prompt with short rolling memory. Direct generate_content
        # avoids the chat helper's model handling and lets us try fallbacks.
        conversation = []
        for item in history:
            role = "Foydalanuvchi" if item["role"] == "user" else "MAXBOT AI"
            conversation.append(f"{role}: {item['text']}")

        contents = (
            system_instruction
            + "\n\n"
            + "\n\n".join(conversation)
            + "\n\nMAXBOT AI:"
        )

        last_error = None

        for model in models:
            try:
                response = await asyncio.to_thread(
                    client_ai.models.generate_content,
                    model=model,
                    contents=contents,
                    config=types.GenerateContentConfig(
                        temperature=0.7,
                        max_output_tokens=1200,
                    ),
                )

                answer = (response.text or "").strip()
                if not answer:
                    continue

                history.append({"role": "model", "text": answer})
                history[:] = history[-AI_MAX_TURNS:]
                return answer

            except Exception as e:
                last_error = str(e)

                # Try the next model if this one is unavailable/unsupported.
                if any(x in last_error.upper() for x in (
                    "404", "NOT_FOUND", "NOT FOUND",
                    "UNSUPPORTED", "INVALID_ARGUMENT"
                )):
                    continue

                if "429" in last_error or "RESOURCE_EXHAUSTED" in last_error:
                    continue

                if "401" in last_error or "403" in last_error or "PERMISSION_DENIED" in last_error:
                    history.pop()
                    return "🔐 **Gemini API key noto‘g‘ri yoki ruxsatsiz.**"

                continue

        history.pop()

        if last_error:
            return (
                "❌ **Gemini barcha mavjud modellarni sinab ko‘rdi, "
                "lekin javob olmadi.**\n\n"
                f"Modellar: `{', '.join(models[:8])}`\n"
                f"Oxirgi xato: `{last_error}`"
            )

        return "⚠️ **AI javob qaytarmadi.**"

    except Exception as e:
        history.pop()
        return f"🌐 **AI xatosi:** `{e}`"


@client.on(events.NewMessage(pattern=r"^\.ai(?:\s+(.+))?$"))
async def ai_command(event):
    prompt = event.pattern_match.group(1)

    if not prompt:
        await event.edit(
            "🧠 **AI**\n\n"
            "Masalan:\n"
            "`.ai salom qalaysan`\n"
            "`.ai menga bugungi reja tuz`\n\n"
            "🧹 `.aiclear` — suhbat xotirasini tozalash"
        )
        return

    await event.edit("🧠 **MAXBOT AI o‘ylayapti...** ⏳")
    answer = await gemini_answer(event.chat_id, prompt)

    # Telegram messages have a length limit; split long AI answers.
    if len(answer) <= 4000:
        await event.edit(answer)
        return

    await event.edit(answer[:4000])
    remaining = answer[4000:]
    while remaining:
        chunk = remaining[:4000]
        remaining = remaining[4000:]
        await client.send_message(event.chat_id, chunk)


@client.on(events.NewMessage(pattern=r"^\.aiclear$"))
async def ai_clear(event):
    AI_HISTORY.pop(event.chat_id, None)
    await event.edit("🧹 **AI xotirasi tozalandi.**")


@client.on(events.NewMessage(pattern=r"^\.aimodel$"))
async def ai_model_command(event):
    await event.edit("🔎 **Gemini modellari tekshirilmoqda...**")

    client_ai, error = get_gemini_client()
    if error:
        await event.edit(f"❌ **Gemini:** `{error}`")
        return

    try:
        models = await asyncio.to_thread(get_available_gemini_models, client_ai)

        if not models:
            await event.edit(
                "❌ **Gemini model topilmadi.**\n\n"
                "API key orqali foydalanish mumkin bo‘lgan Gemini model yo‘q."
            )
            return

        await event.edit(
            "✅ **GEMINI SDK READY**\n\n"
            f"🧠 Birinchi model: `{models[0]}`\n\n"
            "📋 Mavjud modellar:\n"
            + "\n".join(f"• `{m}`" for m in models[:10])
            + "\n\n🚀 `.ai salom qalaysan`"
        )
    except Exception as e:
        await event.edit(f"❌ **Model tekshirish xatosi:** `{e}`")


# =========================================================
# MAIN
# =========================================================

async def main():

    import time
    client._bot_started_at = time.time()

    print()
    print("🤖 UserBot ishga tushmoqda...")
    print()

    try:

        await login()

        print("🚀 UserBot ishlayapti!")
        print()
        print("📌 `.menu` — asosiy menyu")
        print()

        await client.run_until_disconnected()

    except AuthKeyUnregisteredError:

        print()
        print("⚠️ Eski session yaroqsiz.")
        print("🧹 Session tozalanmoqda...")
        print()

        await client.disconnect()

        session_file = SESSION_NAME + ".session"

        if os.path.exists(session_file):

            try:
                os.remove(session_file)
                print("✅ Eski session o‘chirildi.")

            except Exception as e:

                print(
                    f"❌ Sessionni o‘chirib bo‘lmadi: {e}"
                )

        print()
        print("🔄 UserBot qayta ishga tushiriladi...")
        print()

        await asyncio.sleep(2)

        os.execv(
            sys.executable,
            [sys.executable] + sys.argv
        )


# =========================================================
# START
# =========================================================

if __name__ == "__main__":

    try:

        asyncio.run(main())

    except KeyboardInterrupt:

        print()
        print("🛑 UserBot to‘xtatildi.")
