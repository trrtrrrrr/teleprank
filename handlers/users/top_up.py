import datetime
import hashlib

from aiogram.dispatcher import FSMContext
from aiogram.types import CallbackQuery
from aiogram.utils.markdown import hide_link

from data.texts import INVOICE_TEXT
from keyboards.inline.menu_buttons import top_up_cd, invoice_keyboard
from loader import dp, wp
from wayforpay.api import BadGateway


@dp.callback_query_handler(top_up_cd.filter())
async def top_up_amount(call: CallbackQuery, state: FSMContext, callback_data: dict):
    amount = int(callback_data.get('amount'))

    order_time = datetime.datetime.now().timestamp()
    order_date = int(order_time)
    order_id = str(call.from_user.id) + "-" + hashlib.sha1(str(order_date).encode()).hexdigest()
    try:
        invoice = await wp.api.create_invoice(productName="Пранкер бот",
                                              productPrice=amount, productCount=1,
                                              currency="UAH",
                                              order_date=order_date,
                                              first_name=call.from_user.first_name,
                                              last_name=call.from_user.last_name,
                                              order_id=order_id)
    except BadGateway:
        await call.message.edit_text("Извините, но похоже что у платежной системы сейчас проблемы.")
        return
    if not invoice.invoiceUrl:
        await call.message.edit_text("Произошла ошибка..")
        return
    text = INVOICE_TEXT.format(qr_code_pic=hide_link(invoice.qrCode),
                               invoice_link=invoice.invoiceUrl)
    await call.message.edit_text(text=text, reply_markup=invoice_keyboard(invoice))
