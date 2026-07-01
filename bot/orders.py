"""
Order placement orchestrator.
"""

import logging

from bot.client import BinanceClient
from bot.validators import validate_order_inputs

logger = logging.getLogger("trading_bot.orders")


class OrderManager:
    """Orchestrates validation, execution, and response formatting for orders."""

    def __init__(self, client: BinanceClient):
        self.client = client

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: float | None = None,
        stop_price: float | None = None,
    ) -> dict:
        """Validate inputs, execute order, and format the response."""
        validated = validate_order_inputs(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            stop_price=stop_price,
        )

        logger.info(
            "Order request: %s %s %s qty=%s price=%s stop_price=%s",
            validated["side"],
            validated["order_type"],
            validated["symbol"],
            validated["quantity"],
            validated["price"],
            validated["stop_price"],
        )

        response = self.client.place_order(
            symbol=validated["symbol"],
            side=validated["side"],
            order_type=validated["order_type"],
            quantity=validated["quantity"],
            price=validated["price"],
            stop_price=validated["stop_price"],
        )

        result = self._format_response(response, validated)

        logger.info(
            "Order placed successfully: ID=%s Status=%s ExecutedQty=%s AvgPrice=%s",
            result["order_id"],
            result["status"],
            result["executed_qty"],
            result["avg_price"],
        )

        return result

    def _format_response(self, response: dict, validated: dict) -> dict:
        """Extract key metrics from raw response for display."""
        return {
            "order_id": response.get("orderId"),
            "symbol": response.get("symbol", validated["symbol"]),
            "side": response.get("side", validated["side"]),
            "order_type": response.get("type", validated["order_type"]),
            "quantity": response.get("origQty", str(validated["quantity"])),
            "price": response.get("price", "N/A"),
            "stop_price": response.get("stopPrice", "N/A"),
            "status": response.get("status", "UNKNOWN"),
            "executed_qty": response.get("executedQty", "0"),
            "avg_price": response.get("avgPrice", "N/A"),
            "time_in_force": response.get("timeInForce", "N/A"),
            "working_type": response.get("workingType", "N/A"),
            "update_time": response.get("updateTime"),
            "raw_response": response,
        }
