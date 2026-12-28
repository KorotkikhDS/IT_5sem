import asyncio
import logging

from aiogram.client.session.aiohttp import AiohttpSession
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)

TOKEN = '-'

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


class GoldStates(StatesGroup):
    INITIAL = State()
    CHOOSING_PACK = State()
    CHOOSING_PAYMENT = State()

GOLD_PACKS = {
    "pack_100":  {"label": "100 золота",  "price": 49},
    "pack_500":  {"label": "500 золота",  "price": 199},
    "pack_1000": {"label": "1000 золота", "price": 349},
    "pack_5000": {"label": "5000 золота", "price": 1490},
}

def kb_start() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Купить золото", callback_data="start_buy")],
    ])


def kb_packs() -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton(
            text=f"{info['label']} - {info['price']} ₽",
            callback_data=pack_id,
        )]
        for pack_id, info in GOLD_PACKS.items()
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def kb_payment() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Банковская карта", callback_data="pay_card")],
        [InlineKeyboardButton(text="СБП", callback_data="pay_sbp")],
        [InlineKeyboardButton(text="Игровая валюта Steam", callback_data="pay_steam")],
    ])

bot = Bot(token=TOKEN)
dp = Dispatcher(storage=MemoryStorage())

@dp.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    """Команда /start --> состояние INITIAL"""
    await state.clear()
    await state.set_state(GoldStates.INITIAL)
    await message.answer(
        f"Привет, {message.from_user.first_name}\n"
        f"Здесь можно пополнить баланс игрового золота.\n"
        f"Нажми кнопку ниже, чтобы выбрать пакет:",
        reply_markup=kb_start(),
    )

@dp.callback_query(F.data == "start_buy", GoldStates.INITIAL)
async def on_start_buy(callback: CallbackQuery, state: FSMContext):
    await state.set_state(GoldStates.CHOOSING_PACK)
    await callback.message.edit_text(
        "Выберите пакет золота:",
        reply_markup=kb_packs(),
    )
    await callback.answer()

@dp.callback_query(F.data.startswith("pack_"), GoldStates.CHOOSING_PACK)
async def on_pack_chosen(callback: CallbackQuery, state: FSMContext):
    pack = GOLD_PACKS.get(callback.data)
    if pack is None:
        await callback.answer("Неизвестный пакет", show_alert=True)
        return

    await state.update_data(pack_label=pack["label"], pack_price=pack["price"])
    await state.set_state(GoldStates.CHOOSING_PAYMENT)

    await callback.message.edit_text(
        f"Выбран пакет: {pack['label']}\n"
        f"Стоимость: {pack['price']} ₽\n\n"
        f"Выберите способ оплаты:",
        reply_markup=kb_payment(),
    )
    await callback.answer()

@dp.callback_query(F.data.startswith("pay_"), GoldStates.CHOOSING_PAYMENT)
async def on_payment_chosen(callback: CallbackQuery, state: FSMContext):
    payment_map = {
        "pay_card": "Банковская карта",
        "pay_sbp": "СБП",
        "pay_steam": "Игровая валюта Steam",
    }
    payment = payment_map.get(callback.data, "Не указан")
    data = await state.get_data()
    pack_label = data.get("pack_label", "-")
    pack_price = data.get("pack_price", 0)

    order_id = f"ORD-{callback.from_user.id}-{callback.id}"

    await callback.message.edit_text(
        "Заказ сформирован!\n\n"
        f"Номер заказа: {order_id}\n"
        f"Пакет: {pack_label}\n"
        f"К оплате: {pack_price} ₽\n"
        f"Способ: {payment}\n\n"
        "Ссылка на оплату придёт следующим сообщением.\n"
        "Для нового заказа используйте /start."
    )
    await state.clear()
    await callback.answer("Заказ создан!")


#Сообщение вне сценария
@dp.message(GoldStates.INITIAL)
@dp.message(GoldStates.CHOOSING_PACK)
@dp.message(GoldStates.CHOOSING_PAYMENT)
async def on_unexpected_message(message: Message, state: FSMContext):
    current = await state.get_state()
    await message.answer(
        "Пожалуйста, используйте кнопки ниже\n"
        f"(Текущее состояние: {current})"
    )

async def main():
    logger.info("Бот запущен")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
