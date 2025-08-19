import asyncio
import json
import logging
import sys
from math import asinh
from pydoc import describe

from aiogram import Bot, Dispatcher, types, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import parse_mode
from aiogram.exceptions import TelegramAPIError
from aiogram.filters import CommandStart
from aiogram.types import Message, InlineKeyboardButton, InlineKeyboardMarkup, PreCheckoutQuery, LabeledPrice
from aiogram.filters.command import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
from yookassa import Configuration
from yookassa.domain.response import PaymentResponse

import payments
from payments import BotPayment

PAYMENT_STATUS = {
    "pending": "Ожидание оплаты 🕐",
    "waiting_for_capture": "Ожидание оплаты 🕐",
    "canceled": "Платеж отменен ❌",
    "succeeded": "Успешно оплачено ✔️",
}

PRICE = 2000.00

ACTIVE_PAYMENTS = {}

Configuration.account_id = '1134796'
Configuration.secret_key = 'test_KD4hhCL-xygPPKpwX154-n6ezBH9Tmulh50PxfSsTn0'

logging.basicConfig(level=logging.INFO)
bot = Bot(token='8101087688:AAEqbwWp1gQ2dm1cRSzmbyrapAEiv0Acnvg')
dp = Dispatcher()


# Хэндлер на команду /start
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    builder = InlineKeyboardBuilder()
    builder.row(types.InlineKeyboardButton(
        text="Участвовать",
        callback_data="on_start_buy"
    ))
    await message.answer("Меня зовут Юлия Пыхова. Я психолог, телесно-ориентированный терапевт. Мой подход — в мягкой трансформации через работу с телом и психикой. \n\nЧто чаще всего делает человек, когда сталкивается со страхом? Он его не проживает - вытесняет, избегает, переключается - что угодно, кроме проживания.\n\nА между тем, за проживанием страха скрыт большой ресурс и, удивлю - удовольствие.\n\nИ как у любой эмоции у страха есть свой механизм и однажды разобравшись с ним жить становится намного легче!\n\nНа моём онлайн-практикуме разберём:\n\n• механизм проживания страха\n• стратегии реагирования на страх - как прийти к балансу\n• как превратить страх в удовольствие\n• чем отличается страх, фобия и тревожность?\n• природа панических атак и ключи выхода из них\n• механизм отказа от перемен из-за страха и что с этим делать\n• сделаем телесные практики - как помогать себе в моменте\n• практики "'"вдолгую"'", по которым можно будет разбирать свои страхи самостоятельно\n\nДоступ к записям 2 недели + чат со мной, где я буду отвечать на все вопросы.\n\n6 и 7 сентября 17:00 (Мск)", reply_markup=builder.as_markup())

@dp.callback_query(F.data == "on_start_buy")
async def process_start_buy_query(callback: types.CallbackQuery):
    builder = InlineKeyboardBuilder()
    builder.row(types.InlineKeyboardButton(
        text="Оплатить",
        callback_data="on_end_buy"
    ))
    await callback.message.edit_text("Стоимость участия: 2000 🇷🇺RUB\n\nПосле оплаты Вам придёт ссылка на закрытый Телеграм-канал, где будет вся информация по тренингу, ссылки на эфир и ответы на вопросы.", reply_markup=builder.as_markup(), parse_mode="Markdown")

@dp.callback_query(F.data == "on_end_buy")
async def process_end_buy_query(callback: types.CallbackQuery):
    bot_payment = payments.BotPayment(PRICE, "dsadsa")
    bot_payment.create_payment()
    ACTIVE_PAYMENTS[callback.from_user.id] = (bot_payment, callback.message.message_id, callback.message.chat.id)
    await callback.message.edit_text(gen_payment_msg(bot_payment), parse_mode="Markdown")

@dp.shutdown()
async def on_shutdown():
    saved_payments = dict()
    for user_id in ACTIVE_PAYMENTS:
        payment, message_id, chat_id = ACTIVE_PAYMENTS[user_id]
        saved_payments[user_id] = (payment.payment_id, message_id, chat_id)
    json.dump(saved_payments, open("payments.json", "w", encoding="utf-8"))

async def process_buy(payment: payments.BotPayment, message_id: int, chat_id: int):
    await bot.send_message(chat_id=chat_id, text="✔️Поздравляем – регистрация прошла успешно \n\nВы зарегистрированы на онлайн-практикум 'Pro_страхи' \n\nЧто-то не получилось или есть вопросы?  \n\nНапишите мне - \n@yulasha_puhonte\n\nПодписывайтесь на канал: \n\nhttps://t.me/+LuqkdqCf51dlOGIy \n\n📲 На канале будет расписание тренинга, ссылки на онлайн-уроки, запись эфиров и ответы на вопросы.") #, parse_mode="Markdown")

async def process_cancel(payment: payments.BotPayment, message_id: int, chat_id: int):
    await bot.send_message(chat_id=chat_id, text="*Платеж был отменен! ❌*",
                                parse_mode="Markdown")

async def main():
    asyncio.create_task(poller())
    await dp.start_polling(bot)


async def poller():
    while True:
        to_remove = set()
        for user_id in ACTIVE_PAYMENTS.keys():
            try:
                payment, message_id, chat_id = ACTIVE_PAYMENTS[user_id]
                payment.update_payment_info()
                try:
                    await bot.edit_message_text(message_id=message_id, chat_id=chat_id, text=gen_payment_msg(payment), parse_mode="Markdown")
                except TelegramAPIError:
                    ...

                if payment.payment.status == "succeeded":
                    await process_buy(payment, message_id, chat_id)
                    to_remove.add(user_id)
                elif payment.payment.status == "canceled":
                    await process_cancel(payment, message_id, chat_id)
                    to_remove.add(user_id)
            except Exception as e:
                logging.log(logging.WARN, "Failed to update payment")
                print(e)
        for remove in to_remove:
            ACTIVE_PAYMENTS.pop(remove)
        await asyncio.sleep(5)

def gen_payment_msg(payment: BotPayment):
    confirmation = payment.payment.confirmation
    if confirmation is not None:
        return f"*Ссылка платежа:* [ЮКасса]({payment.payment.confirmation.confirmation_url})\n*Статус платежа:* {PAYMENT_STATUS[payment.payment.status]}\n\nПосле оплаты Вам придёт ссылка на закрытый Телеграм-канал, где будет вся информация по тренингу, ссылки на эфир и ответы на вопросы"
    return f"*Ссылка платежа:* [Недействительна]()\n*Статус платежа:* {PAYMENT_STATUS[payment.payment.status]}\n\nПосле оплаты Вам придёт ссылка на закрытый Телеграм-канал, где будет вся информация по тренингу, ссылки на эфир и ответы на вопросы"


if __name__ == "__main__":
    old_payments = json.load(open("payments.json", "r", encoding="utf-8"))
    for user_id in old_payments:
        payment_id, message_id, chat_id = old_payments[user_id]
        ACTIVE_PAYMENTS[user_id] = (BotPayment.from_payment_id(payment_id), message_id, chat_id)

    try:
        asyncio.run(main())
    except Exception as unhandled:
        logging.log(logging.CRITICAL, unhandled)
