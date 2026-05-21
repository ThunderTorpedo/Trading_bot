import hashlib
import hmac
import time
from urllib.parse import urlencode

import requests

from bot.logging_config import get_logger

log = get_logger()

BASE_URL = "https://demo-fapi.binance.com"


class APIError(Exception):
    def __init__(self, status, code, msg):
        self.status = status
        self.code = code
        self.msg = msg
        super().__init__(f"HTTP {status} | code {code}: {msg}")


class BinanceClient:
    def __init__(self, api_key, api_secret):
        self.api_key = api_key
        self.api_secret = api_secret.encode()
        self.session = requests.Session()
        self.session.headers.update({"X-MBX-APIKEY": self.api_key})

    def _sign(self, params):
        query = urlencode(params)
        return hmac.new(self.api_secret, query.encode(), hashlib.sha256).hexdigest()

    def _request(self, method, path, params=None, sign=True):
        params = params or {}

        if sign:
            params["timestamp"] = int(time.time() * 1000)
            params["signature"] = self._sign(params)

        url = BASE_URL + path

        # dont log signature
        log.debug(f"{method} {path} | params: { {k: v for k, v in params.items() if k != 'signature'} }")

        try:
            if method == "GET":
                r = self.session.get(url, params=params, timeout=10)
            elif method == "POST":
                r = self.session.post(url, data=params, timeout=10)
            elif method == "DELETE":
                r = self.session.delete(url, params=params, timeout=10)
        except requests.exceptions.ConnectionError:
            log.error("connection failed - check your internet")
            raise
        except requests.exceptions.Timeout:
            log.error("request timed out")
            raise

        log.debug(f"response {r.status_code}: {r.text[:300]}")

        if not r.ok:
            body = r.json() if r.text else {}
            code = body.get("code", -1)
            msg = body.get("msg", r.text)
            log.error(f"API error {r.status_code} | code={code} | {msg}")
            raise APIError(r.status_code, code, msg)

        return r.json()

    def ping(self):
        return self._request("GET", "/fapi/v1/ping", sign=False)

    def place_order(self, **kwargs):
        return self._request("POST", "/fapi/v1/order", params=kwargs)

    def get_open_orders(self, symbol=None):
        params = {"symbol": symbol} if symbol else {}
        return self._request("GET", "/fapi/v1/openOrders", params=params)

    def cancel_order(self, symbol, order_id):
        return self._request("DELETE", "/fapi/v1/order", params={
            "symbol": symbol,
            "orderId": order_id
        })
