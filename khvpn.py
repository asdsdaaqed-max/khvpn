import asyncio
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from aiogram.enums.parse_mode import ParseMode

# ТВОЙ ТОКЕН (получи у @BotFather)
TOKEN = "8771754965:AAGsFO3SnvT_IFavDvGpfYpi0jOfHZj2voA"

# ТВОЙ TELEGRAM ID (узнай у @userinfobot)
MANAGER_ID = 6856589408  # ЗАМЕНИ НА СВОЙ ID

bot = Bot(token=TOKEN)
dp = Dispatcher()

# === КЛАВИАТУРЫ ===
def main_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💰 Купить", callback_data="buy")],
        [InlineKeyboardButton(text="ℹ️ О VPN", callback_data="about")],
        [InlineKeyboardButton(text="👤 О создателе", callback_data="creator")]
    ])

def buy_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💳 Купить за 199 ₽", callback_data="pay")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="back")]
    ])

# === ОБРАБОТЧИКИ ===
@dp.message(Command("start"))
async def start_cmd(message: types.Message):
    await message.answer(
        "👋 Привет, дорогой пользователь **Kh-VPN**!\nВыбери действие:",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=main_menu()
    )

@dp.callback_query(F.data == "buy")
async def buy_callback(callback: CallbackQuery):
    await callback.message.edit_text(
        "💸 Тариф: **Неделя** — 199 рублей\nНажми кнопку ниже для оплаты:",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=buy_menu()
    )
    await callback.answer()

@dp.callback_query(F.data == "about")
async def about_callback(callback: CallbackQuery):
    await callback.message.edit_text(
        "🔒 **Kh-VPN** — быстрый и безопасный VPN.\n"
        "✅ Нет логов\n"
        "✅ Серверы в 5 странах\n"
        "✅ Поддержка 24/7",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=main_menu()
    )
    await callback.answer()

@dp.callback_query(F.data == "creator")
async def creator_callback(callback: CallbackQuery):
    await callback.message.edit_text(
        "👨‍💻 Создатель: **АЗЕР**\n"
        "По всем вопросам: @azer_support (телеграм)",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=main_menu()
    )
    await callback.answer()

@dp.callback_query(F.data == "pay")
async def pay_callback(callback: CallbackQuery):
    # ССЫЛКА НА СБЕРБАНК (ЗАМЕНИ НА РЕАЛЬНУЮ)
    sber_link = "https://pay.sberbank.ru/some-link"  # СЮДА ТВОЮ ССЫЛКУ

    await callback.message.edit_text(
        f"💳 **Оплата 199 рублей**\n"
        f"[Перейти к оплате через СберБанк]({sber_link})\n\n"
        f"✅ После оплаты нажми кнопку «Оплатил»",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="✅ Я оплатил", callback_data="paid")]
        ])
    )
    await callback.answer()

@dp.callback_query(F.data == "paid")
async def paid_callback(callback: CallbackQuery):
    user = callback.from_user
    username = user.username or user.first_name

    # Уведомление менеджеру (ТЕБЕ)
    await bot.send_message(
        MANAGER_ID,
        f"🔔 **Тук-тук! У тебя новый заказ!**\n\n"
        f"👤 Пользователь: @{username} (ID: {user.id})\n"
        f"📦 Тариф: Неделя / 199 руб\n"
        f"📅 Статус: Ожидает подтверждения",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="💬 Ответить", callback_data=f"reply_{user.id}")]
        ])
    )

    # Ответ пользователю
    await callback.message.edit_text(
        "✅ Спасибо за оплату!\n"
        "Скоро с тобой свяжется менеджер (@azer_support) и выдаст инструкцию.\n"
        "Ожидай 1-2 минуты.",
        parse_mode=ParseMode.MARKDOWN
    )
    await callback.answer()

@dp.callback_query(F.data.startswith("reply_"))
async def reply_to_user(callback: CallbackQuery):
    user_id = int(callback.data.split("_")[1])
    await callback.message.answer(
        f"✍️ Напиши сообщение для пользователя (ID {user_id}):\n"
        f"Используй: /send {user_id} твой текст"
    )
    await callback.answer()

@dp.message(Command("send"))
async def send_to_user(message: types.Message):
    if message.from_user.id != MANAGER_ID:
        await message.answer("❌ Нет доступа")
        return

    parts = message.text.split(maxsplit=2)
    if len(parts) < 3:
        await message.answer("❌ Используй: /send user_id текст")
        return

    user_id = int(parts[1])
    text = parts[2]

    try:
        await bot.send_message(user_id, f"📩 **Менеджер:** {text}", parse_mode=ParseMode.MARKDOWN)
        await message.answer("✅ Сообщение отправлено")
    except:
        await message.answer("❌ Не удалось отправить (пользователь не начал бота)")

@dp.callback_query(F.data == "back")
async def back_callback(callback: CallbackQuery):
    await callback.message.edit_text(
        "👋 Привет, дорогой пользователь Kh-VPN!\nВыбери действие:",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=main_menu()
    )
    await callback.answer()

async def main():
    logging.basicConfig(level=logging.INFO)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
