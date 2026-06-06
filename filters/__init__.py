from aiogram import Dispatcher


from .maintenance import OnMaintenance


def setup(dp: Dispatcher):
    dp.filters_factory.bind(OnMaintenance)
