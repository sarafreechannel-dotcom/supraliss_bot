# bot.py — aiogram 3, меню + уроки c навигацией

import asyncio
import logging

from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from aiogram.filters import CommandStart, Command

from kb import main_kb                   # наш файл с кнопками нижнего меню
from lessons import LESSONS, LESSON_ORDER  # тексты уроков и их порядок

import os
API_TOKEN = os.getenv("API_TOKEN")
assert API_TOKEN, "Не найден токен! Убедись, что переменная API_TOKEN задана."


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

dp = Dispatcher()

# ---------- ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ДЛЯ ИНЛАЙН-КНОПОК ----------

def build_lessons_list_kb() -> InlineKeyboardMarkup:
    """Клавиатура-список уроков (инлайн-кнопки в сообщении)."""
    rows = []
    for key in LESSON_ORDER:
        # Берём первую строку текста урока как заголовок (там уже есть эмодзи и номер)
        title_line = LESSONS[key].split("\n", 1)[0]
        rows.append([InlineKeyboardButton(text=title_line, callback_data=key)])
    return InlineKeyboardMarkup(inline_keyboard=rows)

def build_lesson_nav_kb(current_key: str) -> InlineKeyboardMarkup:
    """Клавиатура навигации внутри урока: Домой и Следующий."""
    idx = LESSON_ORDER.index(current_key)
    buttons = [InlineKeyboardButton(text="🏠 В список", callback_data="back_to_list")]
    if idx < len(LESSON_ORDER) - 1:
        next_key = LESSON_ORDER[idx + 1]
        buttons.append(InlineKeyboardButton(text="⏭ Следующий", callback_data=f"next::{next_key}"))
    return InlineKeyboardMarkup(inline_keyboard=[buttons])

# -------------------------- ХЕНДЛЕРЫ ---------------------------

@dp.message(CommandStart())
@dp.message(Command("menu"))
async def start_cmd(message: Message):
    text = (
        "Привет! Я бот по обучению завивке 🌿\n\n"
        "Выбирай раздел:\n"
        "• 📚 Уроки — базовые материалы\n"
        "• 🧪 Тест — мини-квиз\n"
        "• ❓FAQ — частые вопросы\n"
        "• 📝 Заявка — записаться на обучение/консультацию"
    )
    await message.answer(text, reply_markup=main_kb)

@dp.message(Command("help"))
async def help_cmd(message: Message):
    await message.answer("Пока я умею:\n/start — меню\n/help — подсказка\nКнопки внизу — навигация.")

# --- Кнопка нижнего меню: 📚 Уроки
@dp.message(F.text == "📚 Уроки")
async def show_lessons(message: Message):
    await message.answer("Выбери урок 👇", reply_markup=build_lessons_list_kb())

# Показ конкретного урока по клику на инлайн-кнопку
@dp.callback_query(F.data.startswith("lesson_"))
async def send_lesson(call: CallbackQuery):
    lesson_key = call.data
    text = LESSONS.get(lesson_key, "Урок не найден 😅")
    await call.message.edit_text(text, reply_markup=build_lesson_nav_kb(lesson_key))
    await call.answer()

# Инлайн: «⏭ Следующий»
@dp.callback_query(F.data.startswith("next::"))
async def next_lesson(call: CallbackQuery):
    next_key = call.data.split("next::", 1)[1]
    text = LESSONS.get(next_key, "Дальше уроков нет 🎉")
    await call.message.edit_text(text, reply_markup=build_lesson_nav_kb(next_key))
    await call.answer()

# Инлайн: «🏠 В список»
@dp.callback_query(F.data == "back_to_list")
async def back_to_list(call: CallbackQuery):
    await call.message.edit_text("Выбери урок 👇", reply_markup=build_lessons_list_kb())
    await call.answer()

# --- Кнопка нижнего меню: 🧪 Тест (пока простая заглушка)
@dp.message(F.text == "🧪 Тест")
async def quiz(message: Message):
    await message.answer(
        "Мини-квиз (пока в тексте):\n"
        "Вопрос: Какой признак высокой пористости?\n"
        "A) Волос быстро намокает и быстро сохнет\n"
        "B) Волос плохо держит воду и долго сохнет\n"
        "C) Волос не берёт краситель\n\n"
        "Ответ напиши, например: «Ответ A»."
    )

@dp.message(F.text.regexp(r"^Ответ\s*[Aa]$"))
async def quiz_answer_a(message: Message):
    await message.answer("Верно ✅ Высокопористые волосы быстро впитывают и быстро теряют влагу.")

@dp.message(F.text.regexp(r"^Ответ\s*[BbCc]$"))
async def quiz_answer_wrong(message: Message):
    await message.answer("Почти! ❌ Правильный: A. Разберём причины в уроках.")

# --- Кнопка нижнего меню: ❓FAQ
@dp.message(F.text == "❓FAQ")
async def faq(message: Message):
    await message.answer(
        "FAQ:\n"
        "— Можно ли делать завивку на свежую хну? → риск непредсказуемой реакции, делай тест пряди.\n"
        "— Как выбрать диаметр коклюшек? → желаемый завиток × длина × плотность.\n"
        "— Что с окрашенными блондом волосами? → мягкие составы + обязательный тест пряди."
    )

# --- Кнопка нижнего меню: 📝 Заявка (простая форма в одной строке)
@dp.message(F.text == "📝 Заявка")
async def request_form(message: Message):
    await message.answer(
        "Пришли одной строкой:\n"
        "Имя; Город; Опыт (мес/лет); Контакты\n"
        "Пример: Ольга; Казань; 2 года; @olga +7 999 000-00-00"
    )

@dp.message(F.text.regexp(r".+;.+;.+;.+"))
async def receive_request(message: Message):
    await message.answer("Спасибо! Заявку принял 📨. Скоро свяжемся.")

# -------------------------- ЗАПУСК -----------------------------

async def main():
    bot = Bot(token=API_TOKEN)
    logger.info("Запускаю бота…")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
