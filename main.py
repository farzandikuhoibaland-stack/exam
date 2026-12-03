import os
import asyncio
from aiogram import Bot, F, Dispatcher 
from aiogram.types import (Message, CallbackQuery, KeyboardButton, ReplyKeyboardMarkup,
                            InlineKeyboardButton, InlineKeyboardMarkup)
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from dotenv import load_dotenv
from db import (connect, create_tables, add_car, add_to_my_list, show_cars, 
                show_my_list, get_car, remove_from_list)


load_dotenv()

admin_id = int(os.getenv('admin_id'))
token = os.getenv('token')
bot = Bot(token=token)
dp = Dispatcher()


class AddCar(StatesGroup):
    model = State()
    price_per_day = State()


class RentCar(StatesGroup):
    full_name = State()
    days = State()


def main_menu(user_id):
    if user_id == admin_id:
     return ReplyKeyboardMarkup([
        [KeyboardButton(text = '➕ Add car')], [KeyboardButton(text = '🚗 Cars')],
        [KeyboardButton(text = '📋 My rents')]
    ], resize_keyboard=True)
     
    else:
         return  ReplyKeyboardMarkup([
        [KeyboardButton(text = '🚗 Cars')],[KeyboardButton(text = '📋 My rents')]
    ], resize_keyboard=True)


def cancel_menu():
    ReplyKeyboardMarkup([
        [KeyboardButton(text = '❌ Cancel')]
    ], resize_keyboard= True)


@dp.message(F.text == '/start')
async def start_bot(message: Message):
 await message.answer(f'welcome', reply_markup=main_menu(message.from_user.id))

@dp.message(F.text == '❌ Cancel')
async def cancel_handler(message: Message, state: FSMContext):
 await state.clear()
 await message.answer('operation canceled', reply_markup=main_menu(message.from_user.id))


@dp.message(F.text == '➕ Add car', F.from_user.id == admin_id)
async def add_car_begin(message:Message, state: FSMContext):
 await message.answer('enter model of the car: ', reply_markup= cancel_menu())
 await state.set_state(AddCar.model)

@dp.message(AddCar.model)
async def add_car_model(message: Message, state: FSMContext):
 await state.update_data(model = message.text)
 await message.answer('enter price_per_day: ')
 await state.set_state(AddCar.price_per_day)

@dp.message(AddCar.price_per_day)
async def add_price(message: Message, state = FSMContext):
 data = await state.get_data()
 saved = await add_car(
  model = data['model'],
  price_per_day = int(message.text))
 await state.clear()

 if saved:
  await message.answer('car is added', reply_markup=main_menu(message.from_user.id))
 else:
  await message.answer('smth went wrong', reply_markup=main_menu(message.from_user.id))



@dp.message(F.text == '🚗 Cars')
async def get_cars(message: Message):
 if not await show_cars():
  await message.answer('No cars yet')
  return 
 
 buttons = []
 for c in await show_cars():
  button = InlineKeyboardButton(
   text = f"{c['model']} - {c['price_per_day']})",
   callback_data= f'car: {c['id']}'
  )
  buttons.append([button])


@dp.callback_query(CallbackQuery)

@dp.message(F.text == '📋 My rents')
async def show_my_list():



@dp.message(RentCar.full_name)
async def borrow_full_name(message: Message, state: FSMContext):
    pass

@dp.message(RentCar.days)

@dp.message(F.text == " 📋 My rents ")
async def my_books(message: Message):
   pass



async def main():
    print("bot started")
    await connect()
    await create_tables()
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())






