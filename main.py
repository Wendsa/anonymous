
import os
from aiohttp import web
from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import Message
from aiogram.webhook.aiohttp_server import (
    SimpleRequestHandler,
    setup_application
)

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "7202525669"))

if not TOKEN:
    raise RuntimeError("BOT_TOKEN не задан")

bot = Bot(token=TOKEN)
dp = Dispatcher()

users = set()

@dp.message(CommandStart())
async def start(message: Message):
    if message.from_user.id in users:
        await message.answer("Ты уже отправлял сообщение!")
    else:
        await message.answer(
            "👋 Привет!\n\n"
            "Отправь одно анонимное сообщение."
        )

@dp.message()
async def receive(message: Message):
    user_id = message.from_user.id

    if user_id == ADMIN_ID:
        await message.answer("Ты администратор.")
        return

    if user_id in users:
        await message.answer("❌ Ты уже отправлял сообщение!")
        return

    if not message.text:
        await message.answer("Отправляй только текст.")
        return

    try:
        await bot.send_message(
            ADMIN_ID,
            "📩 Новое анонимное сообщение:\n\n" + message.text
        )

        users.add(user_id)
        await message.answer("✅ Сообщение отправлено!")

    except Exception:
        await message.answer("Ошибка отправки. Попробуй позже.")

async def health(request):
    return web.Response(text="Bot is running!")

async def on_startup(app):
    host = os.getenv("RENDER_EXTERNAL_HOSTNAME")
    if not host:
        raise RuntimeError("Render hostname не найден")

    await bot.set_webhook(f"https://{host}/webhook")

async def on_shutdown(app):
    await bot.session.close()

async def main():
    app = web.Application()

    SimpleRequestHandler(
        dispatcher=dp,
        bot=bot
    ).register(app, path="/webhook")

    app.router.add_get("/", health)

    setup_application(app, dp, bot=bot)

    app.on_startup.append(on_startup)
    app.on_cleanup.append(on_shutdown)

    return app

if __name__ == "__main__":
    web.run_app(
        main(),
        host="0.0.0.0",
        port=int(os.getenv("PORT", "10000"))
  )
  
