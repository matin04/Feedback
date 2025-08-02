# # config.py
# BOT_TOKEN = "8405729855:AAG0W2Va7l3QPtahuyoJFAOckJOYvzmNNSM"
# DB_URL = "sqlite+aiosqlite:///./db.sqlite3"
# ADMIN_ID = 6135974357


# # db.py 
# from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
# from sqlalchemy.orm import sessionmaker, declarative_base
# from sqlalchemy import Column, Integer, String, Boolean, Text
# from config import DB_URL

# engine = create_async_engine(DB_URL)
# async_session = sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
# Base = declarative_base()

# class User(Base):
#     __tablename__ = 'users'
#     id = Column(Integer, primary_key=True, autoincrement=True)
#     username = Column(String)
#     is_admin = Column(Boolean, default=False)
#     phone = Column(String)

# class Feedback(Base):
#     __tablename__ = 'feedback'
#     id = Column(Integer, primary_key=True, autoincrement=True)
#     user_id = Column(Integer)
#     username = Column(String) 
#     message = Column(Text)
#     response = Column(Text)
#     answered = Column(Boolean, default=False)

# # main.py
# # import asyncio
# # from aiogram import Bot, Dispatcher, types, F
# # from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
# # from aiogram.filters import Command
# # from config import BOT_TOKEN, ADMIN_ID
# # from db import async_session, Feedback, Base, engine
# # from sqlalchemy import select, update

# # bot = Bot(BOT_TOKEN)
# # dp = Dispatcher()


# # kb = ReplyKeyboardMarkup(keyboard=[
# #     [KeyboardButton(text="add_fikr")],
# #     [KeyboardButton(text="see_fikrho")],
# # ], resize_keyboard=True)





# # @dp.message(Command("start"))
# # async def start(message: Message):
# #     await message.answer("Салом! Барои ирсоли фикр 'Ирсоли фикр'-ро интихоб кунед.", reply_markup=kb)

# # @dp.message(F.text == "add_fikr")
# # async def ask_feedback(message: Message):
# #     await message.answer("Лутфан фикри худро нависед.")


# # @dp.message(F.chat.id != ADMIN_ID)
# # async def add_feedback(message: Message):
# #     async with async_session() as session:
# #         fb = Feedback(
# #             user_id=message.from_user.id,
# #             username=message.from_user.username or "Номаълум",
# #             message=message.text
# #         )
# #         session.add(fb)
# #         await session.commit()

# #         await message.answer("Фикри шумо қабул шуд. Ташаккур!")
# #         await bot.send_message(
# #             ADMIN_ID,
# #             f" Feedback #{fb.id} аз @{fb.username}:\n{fb.message}\n\n"
# #             f"Барои ҷавоб: /answer {fb.id} матни_ҷавоб"
# #         )


# # @dp.message(F.chat.id == ADMIN_ID)
# # async def admin_commands(message: Message):
# #     if message.text.startswith("/answer"):
# #         parts = message.text.split(maxsplit=2)
# #         if len(parts) < 3:
# #             await message.answer("Истифода: /answer ID матн")
# #             return
# #         feedback_id = int(parts[1])
# #         reply_text = parts[2]

# #         async with async_session() as session:
# #             result = await session.execute(select(Feedback).where(Feedback.id == feedback_id))
# #             fb = result.scalar()
# #             if fb:
# #                 await bot.send_message(fb.user_id, f" Ҷавоб ба фикри шумо:\n{reply_text}")
# #                 await session.execute(update(Feedback).where(Feedback.id == feedback_id).values(
# #                     response=reply_text,
# #                     answered=True
# #                 ))
# #                 await session.commit()
# #                 await message.answer("Ҷавоб фиристода шуд.")
# #             else:
# #                 await message.answer("Фикри бо чунин ID ёфт нашуд.")


# # @dp.message(F.text == "see_fikrho")
# # async def view_feedback(message: Message):
# #     async with async_session() as session:
# #         result = await session.execute(select(Feedback).where(Feedback.answered.is_(False)))
# #         feedbacks = result.scalars().all()
# #         if feedbacks:
# #             response = " Фикрҳои интизори ҷавоб:\n"
# #             for fb in feedbacks:
# #                 response += f"#{fb.id} @{fb.username}: {fb.message}\n"
# #             await message.answer(response)
# #         else:
# #             await message.answer("Ҳеҷ фикри интизор нест.")


# # async def init_db():
# #     async with engine.begin() as conn:
# #         await conn.run_sync(Base.metadata.create_all)


# # async def main():
# #     await init_db()
# #     await dp.start_polling(bot)

# # if __name__ == "__main__":
# #     asyncio.run(main())






# import asyncio
# from aiogram import Bot, Dispatcher, types, F
# from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
# from aiogram.filters import Command
# from aiogram.fsm.context import FSMContext
# from aiogram.fsm.state import State, StatesGroup
# from config import BOT_TOKEN, ADMIN_ID
# from db import async_session, Feedback, Base, engine
# from sqlalchemy import select, update

# bot = Bot(BOT_TOKEN)
# dp = Dispatcher()

# kb = ReplyKeyboardMarkup(keyboard=[
#     [KeyboardButton(text="Ирсоли фикр")],
#     [KeyboardButton(text="Дидани фикрҳо")],
# ], resize_keyboard=True)

# class FeedbackState(StatesGroup):
#     waiting_for_feedback = State()

# @dp.message(Command("start"))
# async def start(message: Message):
#     await message.answer("Салом! Барои ирсоли фикри худ, 'Ирсоли фикр'-ро зер кунед.", reply_markup=kb)

# @dp.message(F.text == "Ирсоли фикр")
# async def ask_feedback(message: Message, state: FSMContext):
#     await message.answer("Лутфан фикри худро нависед:")
#     await state.set_state(FeedbackState.waiting_for_feedback)

# @dp.message(FeedbackState.waiting_for_feedback)
# async def save_feedback(message: Message, state: FSMContext):
#     async with async_session() as session:
#         fb = Feedback(
#             user_id=message.from_user.id,
#             username=message.from_user.username or "Номаълум",
#             message=message.text
#         )
#         session.add(fb)
#         await session.commit()

#         await message.answer("Фикри шумо қабул шуд. Ташаккур!")
#         await bot.send_message(
#             ADMIN_ID,
#             f"Feedback #{fb.id} аз @{fb.username}:\n{fb.message}\n\n"
#             f"Барои ҷавоб: /answer {fb.id} матни_ҷавоб"
#         )
#     await state.clear()

# @dp.message(F.text == "📬 Дидани фикрҳо")
# async def view_feedback(message: Message):
#     if message.chat.id != ADMIN_ID:
#         await message.answer("Ин функсия танҳо барои админ аст.")
#         return

#     async with async_session() as session:
#         result = await session.execute(select(Feedback).where(Feedback.answered.is_(False)))
#         feedbacks = result.scalars().all()
#         if feedbacks:
#             response = "Фикрҳои интизори ҷавоб:\n"
#             for fb in feedbacks:
#                 response += f"#{fb.id} @{fb.username}: {fb.message}\n"
#             await message.answer(response)
#         else:
#             await message.answer("Ҳеҷ фикри интизор нест.")


# @dp.message(F.chat.id == ADMIN_ID)
# async def admin_answer(message: Message):
#     if message.text.startswith("/answer"):
#         parts = message.text.split(maxsplit=2)
#         if len(parts) < 3:
#             await message.answer("Истифода: /answer ID матн")
#             return

#         try:
#             feedback_id = int(parts[1])
#         except ValueError:
#             await message.answer("ID бояд рақам бошад.")
#             return

#         reply_text = parts[2]

#         async with async_session() as session:
#             result = await session.execute(select(Feedback).where(Feedback.id == feedback_id))
#             fb = result.scalar()
#             if fb:
#                 await bot.send_message(fb.user_id, f"Ҷавоб ба фикри шумо:\n{reply_text}")
#                 await session.execute(update(Feedback).where(Feedback.id == feedback_id).values(
#                     response=reply_text,
#                     answered=True
#                 ))
#                 await session.commit()
#                 await message.answer("Ҷавоб фиристода шуд.")
#             else:
#                 await message.answer("Фикри бо чунин ID ёфт нашуд.")

# async def init_db():
#     async with engine.begin() as conn:
#         await conn.run_sync(Base.metadata.create_all)

# async def main():
#     await init_db()
#     await dp.start_polling(bot)

# if __name__ == "__main__":
#     asyncio.run(main())








# @dp.message(F.text=='ADD TASK')
# async def task(message:Message,state:FSMContext):
#     await message.answer('Enter title of task')

# @dp.message(F.text=='SEE TASK')
# async def seet(message:Message):
#     user_id = message.from_user.id
#     async with async_session() as session:
#         show=await session.execute(select(Task).where(Task.user_id == user_id))
#         tasks=show.scalars().all()
#         if not tasks:
#             await message.answer('You dont have any task')
#             return
#         tasks_text = '\n\n'.join(
#     f'id:{i+1}\nTitle: {task.title}\nDescription:{task.description}\nDate:{task.date_to_do}'
#     for i, task in enumerate(tasks)
# )  
#         await message.answer(tasks_text)
        
