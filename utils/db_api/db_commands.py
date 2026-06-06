# from typing import List
import datetime
import logging
from typing import List

from sqlalchemy import and_

from utils.db_api.models import User, Referral, Transaction, Prank, PrankId, PromoCode, Constants
from loader import db


async def add_user(telegram_id, full_name, referrer_id: int = None):
    user = await select_user(telegram_id=telegram_id)
    if not user:  #
        try:
            user = await User(telegram_id=telegram_id, full_name=full_name, created=datetime.datetime.now()).create()
            if referrer_id:
                await Referral(id=telegram_id, referrer_id=referrer_id, timestamp=datetime.datetime.now()).create()
            return user
        except Exception as err:
            logging.error(err)
    else:
        await user.update(full_name=full_name).apply()
        return user


async def add_transaction(telegram_id, delta, order_id, currency="UAH", transaction_type="Пополнение баланса"):
    # transaction_type: Пополнение баланса, Оплата за пранк, Бонус за пополнение, Бонус за реферала
    transaction = Transaction()
    transaction.order_id = order_id
    transaction.currency = currency
    transaction.delta = delta
    transaction.user_id = telegram_id
    transaction.transaction_type = transaction_type
    transaction.timestamp = datetime.datetime.now()
    return await transaction.create()


async def top_up(telegram_id: int, amount: int, order_id: str):
    return await add_transaction(telegram_id, amount, order_id)


async def get_prank_file_id(prank_id) -> PrankId:
    return await PrankId.query.where(PrankId.audio_id == str(prank_id)).gino.first()


async def upload_prank_file_id(prank_id, prank_name, file_id):
    return await PrankId(audio_id=prank_id, file_id=file_id, prank_name=prank_name).create()


async def get_promocode(code) -> PromoCode:
    promo: PromoCode = await PromoCode.query.where(PromoCode.code == str(code)).gino.first()
    return promo


async def load_promocode(code) -> PromoCode:
    return await PromoCode(code=code).create()


async def add_bonus(telegram_id: int, bonus_amount: int, order_id: str, transaction_type=None):
    return await add_transaction(telegram_id, bonus_amount, order_id=order_id,
                                 transaction_type=transaction_type or "Бонус за Пополнение")


async def refund(telegram_id, order_id):
    return await add_transaction(telegram_id, 10, order_id=order_id, transaction_type="Возврат за неуспешный пранк")


async def pay_for_prank(telegram_id, audio_id, second_prank=False):
    balance = await get_balance(telegram_id)
    time = int(datetime.datetime.now().timestamp())
    second_prank = " combination" if second_prank else ""
    order_id = f"{audio_id}-{time}{second_prank}"
    needed_balance = 10 if not second_prank else 20
    if balance >= needed_balance:
        return await add_transaction(telegram_id, delta=-needed_balance,
                                     order_id=order_id,
                                     transaction_type="Оплата за пранк")

    return False


def write_prank_to_db(telegram_id, audio_id, phone_number, prank_name):
    prank = Prank()
    prank.audio_id = audio_id
    prank.user_id = telegram_id
    prank.phone_number = phone_number
    prank.prank_name = prank_name
    return prank


async def add_prank(telegram_id, audio_id, phone_number, prank_name, second_prank=False):
    prank = write_prank_to_db(telegram_id, audio_id, phone_number, prank_name)

    transaction = await pay_for_prank(telegram_id, audio_id, second_prank=second_prank)
    if not transaction:
        raise Exception("No enough money")
    await prank.create()
    if second_prank:
        await write_prank_to_db(telegram_id, second_prank, phone_number, prank_name).create()
    return prank, transaction


async def select_prank(prank_id):
    prank = await Prank.query.where(Prank.id == prank_id).gino.first()
    return prank


async def update_call_id(prank_id, call_id):
    prank = await select_prank(prank_id)
    if not prank:
        logging.error(f"NO USER: {prank_id} {call_id}")
        return
    await prank.update(call_id=call_id, success=True).apply()


async def select_all_users(to_paid_users=False) -> List[User]:
    if not to_paid_users:
        users = await User.query.gino.all()
    else:
        users = await db.select([
            Transaction.user_id
        ]).where(
            Transaction.transaction_type == "Пополнение баланса"
        ).group_by(Transaction.user_id).gino.all()
    return users


async def select_all_transactions(telegram_id) -> List[Transaction]:
    transactions = await Transaction.query.where(Transaction.user_id == telegram_id) \
        .order_by(Transaction.timestamp.asc()) \
        .gino.all()
    return transactions


async def select_sum_transactions(telegram_id) -> int:
    transactions = await db.select([
        db.func.sum(Transaction.delta)]).where(and_(
        Transaction.user_id == telegram_id,
        Transaction.transaction_type == "Пополнение баланса"
    )
    ).gino.scalar()
    return transactions


async def select_sum_transactions_referrals(telegram_id) -> List[list]:
    referrals = await get_referrals(telegram_id)
    list_of_transactions = []
    for referral in referrals:
        transactions = await db.select([
            db.func.sum(Transaction.delta)]).where(and_(
            Transaction.user_id == referral.id,
            Transaction.transaction_type == "Пополнение баланса"
        )
        ).gino.scalar()
        list_of_transactions.append([referral.id, transactions])
    return list_of_transactions


async def export_all_phones() -> List:
    phones = await db.select([Prank.phone_number.distinct()]).gino.all()
    return phones


async def export_all_transactions() -> List:
    transactions = await db.select([
        Transaction.user_id, db.func.sum(Transaction.delta)
    ]).where(
        Transaction.transaction_type == "Пополнение баланса"
    ).group_by(Transaction.user_id).order_by(db.func.sum(Transaction.delta).desc()).gino.all()
    return transactions


async def select_user(telegram_id):
    user = await User.query.where(User.telegram_id == telegram_id).gino.first()
    return user


async def get_balance(telegram_id):
    balance = await db.select([
        db.func.sum(Transaction.delta)
    ]).select_from(
        User.outerjoin(Transaction)
    ).where(
        User.telegram_id == telegram_id
    ).gino.scalar()

    return balance or 0


async def count_referrals(telegram_id):
    return await db.select([
        db.func.count(Referral.id)
    ]).select_from(
        User.outerjoin(Referral)
    ).where(
        User.telegram_id == telegram_id
    ).gino.scalar()


async def get_referrals(telegram_id):
    return await db.select([
        Referral.id
    ]).select_from(
        User.outerjoin(Referral)
    ).where(
        User.telegram_id == telegram_id
    ).gino.all()


async def get_referrer(telegram_id):
    referral = await Referral.query.where(Referral.id == telegram_id).gino.first()
    if referral:
        return referral.referrer_id


async def get_constant_value(key):
    constant = await Constants.query.where(Constants.key == key).gino.first()
    if constant:
        return constant.value
    else:
        await Constants(key=key, value=False).create()


async def update_constant_value(**kwargs):
    for key, value in kwargs.items():
        status = await Constants.update.values(value=value).where(Constants.key == key).gino.status()
        return status


async def delete_user(telegram_id):
    return await User.delete.where(User.telegram_id == telegram_id).gino.status()


async def count_users(today=False, this_week=False):
    if today:
        total = await db.select([
            db.func.count(User.id)]).where(
            db.func.date(User.created) >= datetime.datetime.today()).gino.scalar()
    elif this_week:
        start_of_the_week = (datetime.datetime.now() - datetime.timedelta(days=7)).date()
        total = await db.select([
            db.func.count(User.id)]).where(
            db.func.date(User.created) >= start_of_the_week).gino.scalar()
    else:
        total = await db.func.count(User.id).gino.scalar()
    return total

#
# async def get_top_students(limit=13):
#     tops = await db.select([
#         db.func.sum(Feedback.grade), Student.student_name, Student.progress, Student.id, Feedback.timestamp
#     ]).select_from(
#         Student.outerjoin(Feedback)
#     ).where(Feedback.grade.isnot(None)).group_by(Student.student_name,
#                                                  Student.progress,
#                                                  Student.id,
#                                                  Feedback.timestamp).order_by(
#         db.func.sum(Feedback.grade).desc()).limit(limit).gino.all()
#     return tops
#
#
# async def get_portfolio_grade(student_id):
#     return await db.select([db.func.sum(Feedback.grade)]).where(and_(Feedback.task_type == "portfolio",
#                                                                      Feedback.student_id == student_id)).gino.scalar() or 0
#
#
# async def tasks_done(user_id):
#     return await db.select([Feedback.comment]).where(and_(Feedback.student_id == user_id,
#                                                           Feedback.task_type == "homework")).gino.all()
