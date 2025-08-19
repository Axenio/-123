import asyncio
import logging
import sys
from math import asinh
from pydoc import describe

from aiogram import Bot, Dispatcher, types
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import parse_mode
from aiogram.filters import CommandStart
from aiogram.types import Message, InlineKeyboardButton, InlineKeyboardMarkup, PreCheckoutQuery, LabeledPrice
from aiogram.filters.command import Command

# Включаем логирование, чтобы не пропустить важные сообщения
logging.basicConfig(level=logging.INFO)
# Объект бота
bot = Bot(token = '8101087688:AAEqbwWp1gQ2dm1cRSzmbyrapAEiv0Acnvg')
# Диспетчер
dp = Dispatcher()

# prices
PRICE = types.LabeledPrice(label= 'покупая продукт вы получаете не только грамотную мотивацию но еще и красивую книжку', amount = 100*100)

#buy
# @dp.message_handler(commands= ['buy'])
# async def buy(message: types.Message):
# if config.PAYMENTS_TOKEN.split(':')[1] == 'TEST':
# await bot.send_message(message.chat.id, 'Тестовый платеж!!!')
#
# await bot.send_invoice(message.chat.id,
#                          title='Подписка на бота',
#                          description='Активация подписки',
#                           provider_token = config.PAYMENTS_TOKEN,
#                           currency= 'rub',
#                          photo_url= )



# Хэндлер на команду /start
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer("Меня зовут Юлия Пыхова. Я психолог, телесно-ориентированный терапевт. \n \nМой подход — в мягкой трансформации через работу с телом и психикой.\n \nЧто чаще всего делает человек, когда сталкивается со страхом? Он его не проживает - вытесняет, избегает, переключается - что угодно, кроме проживания.\n \nА между тем, за проживанием страха скрыт большой ресурс и, удивлю - удовольствие.\n \nИ как у любой эмоции у страха есть свой механизм и однажды разобравшись с ним жить становится намного легче!\n \nНа моём онлайн-практикуме разберём:\n \n• механизм проживания страха\n• стратегии реагирования на страх - как прити к балансу\n• как превратить страх в удовольствие\n• чем отличается страх, фобия и тревожность?\n• природа панических атак и ключи выхода из них\n• механизм отказа от перемен из-за страха и что с этим делать\n• сделали телесные практики - как помогать себе в моменте\n• практики 'вдолгую', по которым можно будет разбирать свои страхи самостоятельно\n \n9 и 10 августа 19:00 (Мск)")

# Запуск процесса поллинга новых апдейтов
async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())