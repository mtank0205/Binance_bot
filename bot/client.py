import hashlib
import hmac
import time
from typing import Any, Optional
import urllib.parse

import httpx

from bot.logging_config import setup_logging

logger = setup_logging()

TESTNET_BASE_URL = "https://testnet.binancefuture.com"


class BinanceFuturesClient:
    def __init__(self, api_key: str, api_secret: str, demo: bool = False):
        self.api_key = api_key
        self.api_secret = api_secret
        self.demo = demo
        self.base_url = TESTNET_BASE_URL
        self._client = httpx.Client(base_url=self.base_url, timeout=30)

    def _sign(self, params: dict) -> str:
        query_string = urllib.parse.urlencode(sorted(params.items()))
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        return signature

    def _signed_request(
        self, method: str, endpoint: str, params: Optional[dict] = None
    ) -> Any:
        if self.demo:
            logger.info("DEMO MODE: Simulating API %s %s params=%s", method, endpoint, params)
            if endpoint == "/fapi/v1/order":
                if method == "POST":
                    order_id = int(time.time() * 100)
                    qty = (params or {}).get("quantity", "0.0")
                    price = (params or {}).get("price", "65000.00")
                    order_type = (params or {}).get("type", "MARKET")
                    return {
                        "orderId": order_id,
                        "symbol": (params or {}).get("symbol", "BTCUSDT"),
                        "status": "FILLED" if order_type == "MARKET" else "NEW",
                        "clientOrderId": f"demo_{order_id}",
                        "price": price,
                        "avgPrice": price if order_type == "LIMIT" else "65000.00",
                        "origQty": qty,
                        "executedQty": qty if order_type == "MARKET" else "0.0",
                        "cumQuote": str(float(qty) * 65000.00) if order_type == "MARKET" else "0.0",
                        "timeInForce": (params or {}).get("timeInForce", "GTC"),
                        "type": order_type,
                        "side": (params or {}).get("side"),
                        "updateTime": int(time.time() * 1000),
                    }
                elif method == "GET":
                    return {
                        "orderId": (params or {}).get("orderId", 12345),
                        "symbol": (params or {}).get("symbol", "BTCUSDT"),
                        "status": "FILLED",
                    }
                elif method == "DELETE":
                    return {
                        "orderId": (params or {}).get("orderId", 12345),
                        "symbol": (params or {}).get("symbol", "BTCUSDT"),
                        "status": "CANCELED",
                    }
            elif endpoint == "/fapi/v2/account":
                return {
                    "assets": [
                        {"asset": "USDT", "walletBalance": "10000.00", "unrealizedProfit": "0.00"}
                    ]
                }
            elif endpoint == "/fapi/v1/exchangeInfo":
                return {"symbols": [{"symbol": "BTCUSDT", "status": "TRADING"}]}
            return {}

        if params is None:
            params = {}
        params["timestamp"] = int(time.time() * 1000)
        params["signature"] = self._sign(params)

        headers = {
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded",
        }

        query_string = urllib.parse.urlencode(sorted(params.items()))
        logger.debug("API %s %s query_string=%s", method, endpoint, query_string)

        try:
            if method == "GET":
                resp = self._client.get(f"{endpoint}?{query_string}", headers=headers)
            elif method == "POST":
                resp = self._client.post(endpoint, content=query_string, headers=headers)
            elif method == "DELETE":
                resp = self._client.delete(f"{endpoint}?{query_string}", headers=headers)
            else:
                raise ValueError(f"Unsupported method: {method}")

            logger.debug("API response %s %s", resp.status_code, resp.text)

            if resp.status_code == 200:
                data = resp.json()
                logger.info("API success %s %s", endpoint, data)
                return data
            else:
                err = resp.json()
                logger.error("API error %s %s %s", endpoint, resp.status_code, err)
                raise Exception(f"Binance API error ({resp.status_code}): {err}")

        except httpx.TimeoutException:
            logger.error("Request timed out %s", endpoint)
            raise Exception(f"Request timed out: {endpoint}")
        except httpx.NetworkError as e:
            logger.error("Network error %s %s", endpoint, str(e))
            raise Exception(f"Network error: {e}")
        except Exception as e:
            logger.error("Unexpected error %s %s", endpoint, str(e))
            raise

    def get_server_time(self) -> int:
        if self.demo:
            return int(time.time() * 1000)
        resp = httpx.get(f"{self.base_url}/fapi/v1/time")
        return resp.json()["serverTime"]

    def get_exchange_info(self) -> Any:
        return self._signed_request("GET", "/fapi/v1/exchangeInfo")

    def get_account_info(self) -> Any:
        return self._signed_request("GET", "/fapi/v2/account")

    def get_symbol_price(self, symbol: str) -> dict:
        if self.demo:
            return {"symbol": symbol.upper(), "price": "65000.00"}
        resp = httpx.get(
            f"{self.base_url}/fapi/v1/ticker/price", params={"symbol": symbol}
        )
        return resp.json()

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: Optional[str] = None,
        stop_price: Optional[str] = None,
        time_in_force: str = "GTC",
    ) -> Any:
        params = {
            "symbol": symbol.upper(),
            "side": side.upper(),
            "type": order_type.upper(),
            "quantity": quantity,
        }

        if order_type.upper() == "LIMIT":
            params["price"] = price
            params["timeInForce"] = time_in_force

        if stop_price is not None:
            params["stopPrice"] = stop_price

        logger.info(
            "Placing order: symbol=%s side=%s type=%s qty=%s price=%s",
            symbol,
            side,
            order_type,
            quantity,
            price or "N/A",
        )

        return self._signed_request("POST", "/fapi/v1/order", params)

    def get_order_status(self, symbol: str, order_id: int) -> Any:
        params = {"symbol": symbol.upper(), "orderId": order_id}
        return self._signed_request("GET", "/fapi/v1/order", params)

    def cancel_order(self, symbol: str, order_id: int) -> Any:
        params = {"symbol": symbol.upper(), "orderId": order_id}
        return self._signed_request("DELETE", "/fapi/v1/order", params)

    def close(self):
        self._client.close()
