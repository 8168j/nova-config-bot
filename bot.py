
import os
import asyncio
import logging
import sqlite3

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    Message,
    ReplyKeyboardMarkup,
    KeyboardButton
)

logging.basicConfig(level=logging.INFO)

TOKEN = os.getenv("BOT_TOKEN") or os.getenv("TELEGRAM_BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

if not TOKEN:
    raise ValueError("BOT_TOKEN تنظیم نشده است")

if ADMIN_ID == 0:
    raise ValueError("ADMIN_ID تنظیم نشده است")

bot = Bot(token=TOKEN)
dp = Dispatcher()

db = sqlite3.connect("nova_config.db")
db.execute("""
CREATE TABLE IF NOT EXISTS customers (
    user_id INTEGER PRIMARY KEY,
    username TEXT
)
""")
db.commit()

main_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🛒 خرید کانفیگ")],
        [KeyboardButton(text="🔋 شارژ و تمدید"),
         KeyboardButton(text="🎁 کد هدیه")],
        [KeyboardButton(text="👥 دعوت دوستان"),
         KeyboardButton(text="📞 پشتیبانی")],
        [KeyboardButton(text="📋 راهنمای خرید")]
    ],
    resize_keyboard=True
)

@dp.message(CommandStart())
async def start(message: Message):
    db.execute(
        "INSERT OR REPLACE INTO customers VALUES (?, ?)",
        (message.from_user.id, message.from_user.username or "")
    )
    db.commit()

    await message.answer(
        "🌟 به NOVA CONFIG خوش آمدید!\n\n"
        "فروش انواع کانفیگ و خدمات پشتیبانی\n"
        "لطفاً از منوی زیر استفاده کنید.",
        reply_markup=main_menu
    )


@dp.message(F.text == "🛒 خرید کانفیگ")
async def products(message: Message):
    await message.answer(
        "📦 محصولات NOVA CONFIG\n\n"
        "1️⃣ کانفیگ حجمی\n"
        "2️⃣ کانفیگ نامحدود\n\n"
        "برای ثبت سفارش، نام محصول موردنظر را "
        "برای پشتیبانی ارسال کنید."
    )


@dp.message(F.text == "🔋 شارژ و تمدید")
async def recharge(message: Message):
    await message.answer(
        "🔋 درخواست شارژ یا تمدید\n"
        "لطفاً درخواست خود را برای پشتیبانی ارسال کنید."
    )


@dp.message(F.text == "🎁 کد هدیه")
async def gift(message: Message):
    await message.answer(
        "🎁 کد هدیه خود را برای پشتیبانی ارسال کنید."
    )


@dp.message(F.text == "👥 دعوت دوستان")
async def referral(message: Message):
    me = await bot.get_me()
    link = f"https://t.me/{me.username}?start={message.from_user.id}"

    await message.answer(
        "👥 لینک دعوت اختصاصی شما:\n"
        f"{link}\n\n"
        "به ازای هر ۵ دعوت معتبر، ۵ گیگ "
        "هدیه با اعتبار ۷ روز دریافت می‌کنید."
    )


@dp.message(F.text == "📞 پشتیبانی")
async def support(message: Message):
    await message.answer(
        "📞 پیام خود را به صورت متنی ارسال کنید "
        "تا برای مدیر فرستاده شود."
    )


@dp.message(F.text == "📋 راهنمای خرید")
async def guide(message: Message):
    await message.answer(
        "📋 راهنمای خرید NOVA CONFIG\n\n"
        "۱. محصول موردنظر را انتخاب کنید.\n"
        "۲. روش پرداخت را مشخص کنید.\n"
        "۳. رسید پرداخت را ارسال کنید.\n"
        "۴. پس از تأیید مدیر، سفارش شما بررسی می‌شود."
    )


@dp.message(F.from_user.id != ADMIN_ID)
async def customer_message(message: Message):
    if not message.text:
        await message.answer("لطفاً فعلاً پیام متنی ارسال کنید.")
        return

    try:
        await bot.send_message(
            ADMIN_ID,
            f"📩 پیام مشتری\n"
            f"نام: {message.from_user.full_name}\n"
            f"شناسه: {message.from_user.id}\n\n"
            f"{message.text}"
        )
        await message.answer("✅ پیام شما برای پشتیبانی ارسال شد.")
    except Exception:
        logging.exception("Customer message error")
        await message.answer("ارسال پیام ناموفق بود.")


@dp.message(F.from_user.id == ADMIN_ID)
async def admin_message(message: Message):
    await message.answer(
        "پیام مدیر دریافت شد. برای پاسخ به مشتری، "
        "در نسخه بعدی سیستم پاسخ مستقیم را اضافه می‌کنیم."
    )


async def main():
    await bot.delete_webhook(drop_pending_updates=True)
    logging.info("NOVA CONFIG started")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
