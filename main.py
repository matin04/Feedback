import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage  
from config import BOT_TOKEN, ADMIN_ID
from db import async_session, Feedback, Base, engine
from sqlalchemy import select, update

bot = Bot(BOT_TOKEN)
storage = MemoryStorage()   
dp = Dispatcher(storage=storage)  

kb = ReplyKeyboardMarkup(keyboard=[
    [KeyboardButton(text="Ирсоли фикр")],
    [KeyboardButton(text="Дидани фикрҳо")],  
], resize_keyboard=True)

class FeedbackState(StatesGroup):
    feedback = State()

@dp.message(Command("start"))
async def start(message: Message):
    await message.answer("Салом! Шумо метавонед фикрҳои худро ирсол намоед. Барои фикрҳои худро ирсон кардан аз кнопкаи ирсоли фикр истифода баред. зуд боз дар ҳамин фикратонро нанависед. балки тугмаро зер карда баъд фикротона рои кнен", reply_markup=kb)

@dp.message(F.text == "Ирсоли фикр")
async def ask_feedback(message: Message, state: FSMContext):
    await message.answer("Лутфан фикри худро нависед:")
    await state.set_state(FeedbackState.feedback)

@dp.message(FeedbackState.feedback)
async def save_feedback(message: Message, state: FSMContext):
    async with async_session() as session:
        fb = Feedback(
            user_id=message.from_user.id,
            username=message.from_user.username or "Номаълум",
            message=message.text
        )
        session.add(fb)
        await session.commit()

        await message.answer("Фикри шумо қабул шуд.")
        await bot.send_message(
            ADMIN_ID,
            f"Feedback {fb.id} аз @{fb.username}:\n{fb.message}\n\n"
            f"Барои ҷавоб: /answer {fb.id} матни_ҷавоб"
        )
    await state.clear()

@dp.message(F.text == "Дидани фикрҳо")
async def view_feedback(message: Message):
    if message.chat.id != ADMIN_ID:
        await message.answer("Ин функсия танҳо барои админ аст.")
        return

    async with async_session() as session:
        result = await session.execute(select(Feedback).where(Feedback.answered.is_(False)))
        feedbacks = result.scalars().all()
        if feedbacks:
            response = "Фикрҳои интизори ҷавоб:\n"
            for fb in feedbacks:
                response += f"{fb.id} @{fb.username}: {fb.message}\n"
            await message.answer(response)
        else:
            await message.answer("Ҳеҷ фикри интизор нест.")


@dp.message(F.chat.id == ADMIN_ID)
async def admin_answer(message: Message):
    if message.text.startswith("/answer"):
        parts = message.text.split(maxsplit=2)
        if len(parts) < 3:
            await message.answer("Истифода: /answer ID матн")
            return

        try:
            feedback_id = int(parts[1])
        except ValueError:
            await message.answer("ID бояд рақам бошад.")
            return

        reply_text = parts[2]

        async with async_session() as session:
            result = await session.execute(select(Feedback).where(Feedback.id == feedback_id))
            fb = result.scalar()
            if fb:
                await bot.send_message(fb.user_id, f"Ҷавоб ба фикри шумо:\n{reply_text}")
                await session.execute(update(Feedback).where(Feedback.id == feedback_id).values(
                    response=reply_text,
                    answered=True
                ))
                await session.commit()
                await message.answer("Ҷавоб фиристода шуд.")
            else:
                await message.answer("Фикри бо чунин ID ёфт нашуд.")

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

async def main():
    await init_db()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())

