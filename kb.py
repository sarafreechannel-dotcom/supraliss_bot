from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

main_kb = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📚 Уроки"), KeyboardButton(text="🧪 Тест")],
        [KeyboardButton(text="❓FAQ"), KeyboardButton(text="📝 Заявка")]
    ],
    resize_keyboard=True,
    one_time_keyboard=False
)
