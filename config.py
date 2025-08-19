    def get_purchase_keyboard() -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text='купить', callback_data='purchase_1'),],
            [InlineKeyboardButton(text='купить', callback_data='purchase_2'),]
        ])

@dp.message(CommandStart())
async def comand_start_handler(message: Message) -> None:
    await message.answer('Хотите оплатить?', reply_markup=get_purchase_keyboard())