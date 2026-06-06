import datetime
import hashlib
import json
import logging
from dataclasses import dataclass

import aiohttp
import requests

from .constants import API_URL
from .utils import generate_signature


@dataclass
class Invoice:
    reason: str
    reasonCode: str
    invoiceUrl: str = None
    qrCode: str = None


# noinspection PyMethodMayBeStatic
class BadGateway(Exception):
    pass


async def _query(params, url=API_URL):
    async with aiohttp.ClientSession() as session:
        async with session.post(url, verify_ssl=False, json=params) as resp:
            try:
                # js = await resp.json()
                text = await resp.text()
                try:
                    json_data = json.loads(text)
                except json.decoder.JSONDecodeError as err:
                    logging.error(f"ERROR: {err.__class__.__name__}: {err}. TEXT: {text}")
                    if "bad gateway" in text.lower():
                        raise BadGateway()
                logging.info(f"RESPONSE: ----{resp}-{json_data}--")

                return json_data

            except aiohttp.ContentTypeError:
                logging.info(f"aiohttp.ContentTypeError: ----{resp}-----{params}")


class Api:
    def __init__(self, merchant_account, merchant_key, merchant_domain, webhook_url):
        self.merchant_account = merchant_account
        self.merchant_key = merchant_key
        self.merchant_domain = merchant_domain
        self.webhook_url = webhook_url

    async def verify(self, data, return_url=""):
        """
        Cart verification and receiving token(Verify)
        :param data:
        :param return_url:
        :return:
        """
        # merchantAccount, merchantDomainName, orderReference, amount, currency
        signature_data = f"{self.merchant_account};{self.merchant_domain};1;0;UAH"
        params = {
            "transactionType": "VERIFY",
            "merchantAccount": self.merchant_account,
            "merchantAuthType": "SimpleSignature",
            "merchantDomainName": self.merchant_domain,
            "merchantSignature": generate_signature(self.merchant_key, signature_data),
            "apiVersion": 1,
            "orderReference": data["order_id"],
            "amount": "0",
            "currency": "UAH",
            "card": data["number"],
            "expMonth": data["date"].strip().split("/")[0],
            "expYear": "20" + "/".join((data["date"]).split("/")[1:]).strip(),
            "cardCvv": data["cvv"],
            "cardHolder": data["cardholder"],
            "clientFirstName": data["cardholder"].strip().split(" ")[0],
            "clientLastName": " ".join((data["cardholder"] + " ").split(" ")[1:]).strip(),
            "clientCountry": "UA",
            "clientEmail": data["email"],
            "clientPhone": data["phone"],
        }
        if return_url:
            params["return_url"] = return_url
        response = await _query(params)
        return response

    async def create_invoice(self, productName, productPrice, productCount, currency,
                       order_date, first_name, last_name,
                       order_id):
        # merchantAccount, merchantDomainName, orderReference, orderDate, amount, currency,
        # productName[0], productName[1]..., productName[n],
        # productCount[0], productCount[1],..., productCount[n],
        # productPrice[0], productPrice[1],..., productPrice[n]
        signature_data = ";".join(str(param) for param in [
                self.merchant_account,
                self.merchant_domain, order_id, order_date, productPrice, currency,
                productName,
                productCount,
                productPrice])
        merchantSignature = generate_signature(self.merchant_key, signature_data)

        params = {
            "transactionType": "CREATE_INVOICE",
            "merchantAccount": self.merchant_account,
            "merchantAuthType": "SimpleSignature",
            "merchantDomainName": self.merchant_domain,
            "merchantSignature": merchantSignature,
            "apiVersion": 1,
            "language": "RU",
            "notifyMethod": "bot",
            "orderDate": order_date,
            "serviceUrl": self.webhook_url,

            "orderReference": order_id,
            "amount": productPrice,
            "currency": currency,

            "productName": [productName],
            "productPrice": [productPrice],
            "productCount": [productCount],
            "paymentSystems": ";".join(
                ["card", "privat24", "masterPass", "visaCheckout", "applePay", "googlePay"]),

            "clientFirstName": first_name,
            "clientLastName": last_name,
        }
        logging.info(params)
        response = await _query(params)
        return Invoice(**response)
