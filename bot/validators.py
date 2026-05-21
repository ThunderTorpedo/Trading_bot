from decimal import Decimal, InvalidOperation


VALID_SIDES = ("BUY", "SELL")
VALID_TYPES = ("MARKET", "LIMIT", "STOP")


class ValidationError(Exception):
    pass


def validate(symbol, side, order_type, quantity, price=None, stop_price=None, tif="GTC"):
    errors = []

    symbol = symbol.upper().strip()
    if not symbol.isalnum() or not (3 <= len(symbol) <= 20):
        errors.append(f"bad symbol: '{symbol}'")

    side = side.upper().strip()
    if side not in VALID_SIDES:
        errors.append(f"side must be BUY or SELL, got '{side}'")

    order_type = order_type.upper().strip()
    if order_type not in VALID_TYPES:
        errors.append(f"type must be MARKET/LIMIT/STOP, got '{order_type}'")

    try:
        qty = Decimal(str(quantity))
        if qty <= 0:
            raise ValueError
    except (InvalidOperation, ValueError):
        errors.append(f"quantity must be a positive number, got '{quantity}'")

    # price checks
    if order_type in ("LIMIT", "STOP"):
        if price is None:
            errors.append(f"price is required for {order_type} orders")
        else:
            try:
                p = Decimal(str(price))
                if p <= 0:
                    raise ValueError
            except (InvalidOperation, ValueError):
                errors.append(f"price must be a positive number, got '{price}'")

    if order_type == "STOP":
        if stop_price is None:
            errors.append("stop_price is required for STOP orders")
        else:
            try:
                sp = Decimal(str(stop_price))
                if sp <= 0:
                    raise ValueError
            except (InvalidOperation, ValueError):
                errors.append(f"stop_price must be positive, got '{stop_price}'")

    if tif.upper() not in ("GTC", "IOC", "FOK"):
        errors.append(f"tif must be GTC/IOC/FOK, got '{tif}'")

    if errors:
        raise ValidationError("\n".join(f"  - {e}" for e in errors))

    result = {
        "symbol": symbol,
        "side": side,
        "order_type": order_type,
        "quantity": str(Decimal(str(quantity))),
        "tif": tif.upper(),
    }
    if price is not None:
        result["price"] = str(Decimal(str(price)))
    if stop_price is not None:
        result["stop_price"] = str(Decimal(str(stop_price)))

    return result
