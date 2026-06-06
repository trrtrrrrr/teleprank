import asyncio
import datetime
import logging
from collections import OrderedDict
import pandas as pd
import concurrent.futures
from loader import bot


async def export_phones(admin, phones):
    date = datetime.datetime.now().today().date()
    name = f"export-{date}.xlsx"
    dframe = OrderedDict([("Номера телефонов", [phone for phone, in phones])])
    df = pd.DataFrame(dframe)
    df.index = df.index + 1

    await run_blocking_cpu(save_excel_phones, df, name)

    with open(name, "rb") as file:
        await bot.send_document(admin, file)


async def export_transactions_referrals(admin, transactions):
    date = datetime.datetime.now().today().date()
    name = f"export-ref-{date}.xlsx"
    dframe = OrderedDict([
        ("ID реферала", [id for id, transaction in transactions]),
        ("Сумма пополнения", [transaction for id, transaction in transactions]),
    ])
    df = pd.DataFrame(dframe)
    df.index = df.index + 1

    await run_blocking_cpu(save_excel_transactions, df, name)

    with open(name, "rb") as file:
        await bot.send_document(admin, file)


async def export_transactions(admin, transactions):
    date = datetime.datetime.now().today().date()
    name = f"transactions-export-{date}.xlsx"
    dframe = OrderedDict(
        [
            ("ID пользователя", [id for id, transaction, in transactions]),
            ("Сумма пополнений", [transaction for id, transaction, in transactions]),
        ])
    df = pd.DataFrame(dframe)
    df.index = df.index + 1

    await run_blocking_cpu(save_excel_transactions, df, name)

    with open(name, "rb") as file:
        await bot.send_document(admin, file)


def save_excel_phones(dframe: pd.DataFrame, name):
    writer = pd.ExcelWriter(name, engine='xlsxwriter')
    dframe.to_excel(writer, "Exported Phones")
    worksheet = writer.sheets["Exported Phones"]
    workbook = writer.book

    format = workbook.add_format({"align": "center"})
    worksheet.set_column("B:B", 25, format)
    writer.save()


def save_excel_transactions(dframe: pd.DataFrame, name):
    writer = pd.ExcelWriter(name, engine='xlsxwriter')
    dframe.to_excel(writer, "Exported Transactions")
    worksheet = writer.sheets["Exported Transactions"]
    workbook = writer.book

    format = workbook.add_format({"align": "center"})
    worksheet.set_column("B:C", 25, format)
    writer.save()


async def run_blocking_io(func, *args):
    loop = asyncio.get_running_loop()

    with concurrent.futures.ThreadPoolExecutor() as pool:
        result = await loop.run_in_executor(
            pool, func, *args)
    return result


async def run_blocking_cpu(func, *args):
    loop = asyncio.get_running_loop()

    with concurrent.futures.ProcessPoolExecutor() as pool:
        result = await loop.run_in_executor(
            pool, func, *args)
    return result
