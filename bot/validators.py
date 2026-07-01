"""
Input validation logic for trading bot commands.
"""

from bot import ValidationError

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_MARKET"}


def validate_symbol(symbol: str) -> str:
    """Validate and normalize trading pair symbol."""
    if not symbol or not symbol.strip():
        raise ValidationError("Symbol cannot be empty.")

    symbol = symbol.strip().upper()

    if not symbol.isalpha():
        raise ValidationError(f"Invalid symbol '{symbol}'. Symbol must contain only letters.")

    if not symbol.endswith("USDT"):
        raise ValidationError(f"Invalid symbol '{symbol}'. Symbol must end with 'USDT' (e.g., BTCUSDT).")

    if len(symbol) < 5:
        raise ValidationError(f"Invalid symbol '{symbol}'. Symbol is too short.")

    return symbol


def validate_side(side: str) -> str:
    """Validate and normalize order side."""
    if not side or not side.strip():
        raise ValidationError("Side cannot be empty.")

    side = side.strip().upper()

    if side not in VALID_SIDES:
        raise ValidationError(f"Invalid side '{side}'. Must be one of: {', '.join(VALID_SIDES)}.")

    return side


def validate_order_type(order_type: str) -> str:
    """Validate and normalize order type."""
    if not order_type or not order_type.strip():
        raise ValidationError("Order type cannot be empty.")

    order_type = order_type.strip().upper()

    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError(f"Invalid order type '{order_type}'. Must be one of: {', '.join(VALID_ORDER_TYPES)}.")

    return order_type


def validate_quantity(quantity: float) -> float:
    """Validate order quantity."""
    try:
        quantity = float(quantity)
    except (TypeError, ValueError):
        raise ValidationError(f"Invalid quantity '{quantity}'. Must be a valid number.")

    if quantity <= 0:
        raise ValidationError(f"Invalid quantity '{quantity}'. Must be a positive number.")

    return quantity


def validate_price(price: float | None, order_type: str) -> float | None:
    """Validate order price based on order type requirements."""
    requires_price = order_type == "LIMIT"

    if requires_price and price is None:
        raise ValidationError(f"Price is required for {order_type} orders.")

    if price is not None:
        try:
            price = float(price)
        except (TypeError, ValueError):
            raise ValidationError(f"Invalid price '{price}'. Must be a valid number.")

        if price <= 0:
            raise ValidationError(f"Invalid price '{price}'. Must be a positive number.")

    return price


def validate_stop_price(stop_price: float | None, order_type: str) -> float | None:
    """Validate stop trigger price for STOP_MARKET orders."""
    if order_type == "STOP_MARKET" and stop_price is None:
        raise ValidationError("Stop price is required for STOP_MARKET orders.")

    if stop_price is not None:
        try:
            stop_price = float(stop_price)
        except (TypeError, ValueError):
            raise ValidationError(f"Invalid stop price '{stop_price}'. Must be a valid number.")

        if stop_price <= 0:
            raise ValidationError(f"Invalid stop price '{stop_price}'. Must be a positive number.")

    return stop_price


def validate_order_inputs(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float | None = None,
    stop_price: float | None = None,
) -> dict:
    """Validate all order inputs and return normalized values."""
    validated_type = validate_order_type(order_type)

    return {
        "symbol": validate_symbol(symbol),
        "side": validate_side(side),
        "order_type": validated_type,
        "quantity": validate_quantity(quantity),
        "price": validate_price(price, validated_type),
        "stop_price": validate_stop_price(stop_price, validated_type),
    }
