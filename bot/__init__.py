"""
Binance Futures Testnet Trading Bot Exceptions and initialization.
"""

__version__ = "1.0.0"


class BotError(Exception):
    """Base exception for all trading bot errors."""
    pass


class ValidationError(BotError):
    """Raised when user input validation fails."""
    pass


class BinanceAPIError(BotError):
    """Raised when the Binance API returns an error response."""

    def __init__(self, status_code: int, error_code: int, error_message: str):
        self.status_code = status_code
        self.error_code = error_code
        self.error_message = error_message
        super().__init__(
            f"Binance API Error [{status_code}]: {error_code} - {error_message}"
        )


class NetworkError(BotError):
    """Raised when a network-level failure occurs."""
    pass
