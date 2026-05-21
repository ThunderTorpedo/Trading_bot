from bot.client import BinanceClient, APIError
from bot.validators import validate, ValidationError
from bot.logging_config import get_logger

log = get_logger()


def _fmt_result(r):
    # normalize the response so cli doesnt have to care about raw json
    avg = r.get("avgPrice") or r.get("price") or "0"
    return {
        "order_id": r.get("orderId"),
        "symbol": r.get("symbol"),
        "side": r.get("side"),
        "type": r.get("type"),
        "status": r.get("status"),
        "orig_qty": r.get("origQty"),
        "executed_qty": r.get("executedQty"),
        "avg_price": avg,
        "price": r.get("price"),
        "stop_price": r.get("stopPrice"),
        "tif": r.get("timeInForce"),
        "raw": r,
    }


def place_market(client: BinanceClient, symbol, side, quantity):
    try:
        v = validate(symbol, side, "MARKET", quantity)
    except ValidationError as e:
        log.warning(f"validation failed:\n{e}")
        return {"success": False, "error": str(e)}

    log.info(f"placing MARKET {v['side']} {v['quantity']} {v['symbol']}")

    try:
        resp = client.place_order(
            symbol=v["symbol"],
            side=v["side"],
            type="MARKET",
            quantity=v["quantity"],
        )
        result = _fmt_result(resp)
        log.info(f"order ok | id={result['order_id']} status={result['status']} executedQty={result['executed_qty']} avgPrice={result['avg_price']}")
        return {"success": True, **result}
    except (APIError, Exception) as e:
        log.error(f"MARKET order failed: {e}")
        return {"success": False, "error": str(e)}


def place_limit(client: BinanceClient, symbol, side, quantity, price, tif="GTC"):
    try:
        v = validate(symbol, side, "LIMIT", quantity, price=price, tif=tif)
    except ValidationError as e:
        log.warning(f"validation failed:\n{e}")
        return {"success": False, "error": str(e)}

    log.info(f"placing LIMIT {v['side']} {v['quantity']} {v['symbol']} @ {v['price']}")

    try:
        resp = client.place_order(
            symbol=v["symbol"],
            side=v["side"],
            type="LIMIT",
            quantity=v["quantity"],
            price=v["price"],
            timeInForce=v["tif"],
        )
        result = _fmt_result(resp)
        log.info(f"order ok | id={result['order_id']} status={result['status']}")
        return {"success": True, **result}
    except (APIError, Exception) as e:
        log.error(f"LIMIT order failed: {e}")
        return {"success": False, "error": str(e)}


def place_stop_limit(client: BinanceClient, symbol, side, quantity, price, stop_price, tif="GTC"):
    # note: demo-fapi doesnt support this, works on testnet.binancefuture.com
    try:
        v = validate(symbol, side, "STOP", quantity, price=price, stop_price=stop_price, tif=tif)
    except ValidationError as e:
        log.warning(f"validation failed:\n{e}")
        return {"success": False, "error": str(e)}

    log.info(f"placing STOP {v['side']} {v['quantity']} {v['symbol']} @ limit={v['price']} stop={v['stop_price']}")

    try:
        resp = client.place_order(
            symbol=v["symbol"],
            side=v["side"],
            type="STOP",
            quantity=v["quantity"],
            price=v["price"],
            stopPrice=v["stop_price"],
            timeInForce=v["tif"],
        )
        result = _fmt_result(resp)
        log.info(f"order ok | id={result['order_id']} status={result['status']}")
        return {"success": True, **result}
    except (APIError, Exception) as e:
        log.error(f"STOP order failed: {e}")
        return {"success": False, "error": str(e)}
