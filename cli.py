"""
CLI entry point for the Binance Futures Trading Bot.
"""

import logging
import os

import typer
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt, Confirm

from bot import BinanceAPIError, NetworkError, ValidationError
from bot.client import BinanceClient
from bot.logging_config import setup_logging
from bot.orders import OrderManager

load_dotenv()
console = Console()

app = typer.Typer(
    name="trading-bot",
    help="Binance Futures Testnet Trading Bot.",
    add_completion=False,
)


def _get_client() -> BinanceClient:
    """Create a BinanceClient using credentials from environment."""
    api_key = os.getenv("BINANCE_TESTNET_API_KEY")
    api_secret = os.getenv("BINANCE_TESTNET_API_SECRET")

    if not api_key or not api_secret:
        console.print(
            Panel(
                "[bold red]❌ Missing API credentials![/bold red]\n\n"
                "Please configure BINANCE_TESTNET_API_KEY and BINANCE_TESTNET_API_SECRET in your .env file.",
                title="Configuration Error",
                border_style="red",
            )
        )
        raise typer.Exit(code=1)

    return BinanceClient(api_key, api_secret)


def _print_order_summary(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float | None,
    stop_price: float | None,
):
    """Print order summary before execution."""
    table = Table(
        title="📋 Order Request Summary",
        border_style="cyan",
        show_header=False,
    )
    table.add_column("Field", style="bold")
    table.add_column("Value", style="yellow")

    table.add_row("Symbol", symbol.upper())

    if side.upper() == "BUY":
        table.add_row("Side", f"[green]{side.upper()}[/green]")
    else:
        table.add_row("Side", f"[red]{side.upper()}[/red]")

    table.add_row("Type", order_type.upper())
    table.add_row("Quantity", str(quantity))

    if price is not None:
        table.add_row("Price", str(price))
    if stop_price is not None:
        table.add_row("Stop Price", str(stop_price))

    console.print()
    console.print(table)
    console.print()


def _print_order_result(result: dict):
    """Print response summary after execution."""
    is_success = result["status"] in ("NEW", "FILLED", "PARTIALLY_FILLED")

    if is_success:
        title = "✅ Order Placed Successfully"
        border_style = "green"
    else:
        title = "⚠️ Order Status"
        border_style = "yellow"

    table = Table(title=title, border_style=border_style, show_header=False)
    table.add_column("Field", style="bold")
    table.add_column("Value", style="bright_white")

    table.add_row("Order ID", str(result["order_id"]))
    table.add_row("Symbol", result["symbol"])

    if result["side"] == "BUY":
        table.add_row("Side", f"[green]{result['side']}[/green]")
    else:
        table.add_row("Side", f"[red]{result['side']}[/red]")

    table.add_row("Type", result["order_type"])

    if is_success:
        table.add_row("Status", f"[green]{result['status']}[/green]")
    else:
        table.add_row("Status", f"[yellow]{result['status']}[/yellow]")

    table.add_row("Quantity", result["quantity"])
    table.add_row("Executed Qty", result["executed_qty"])
    table.add_row("Price", result["price"])
    table.add_row("Avg Price", result["avg_price"])

    if result.get("stop_price") and result["stop_price"] != "N/A":
        table.add_row("Stop Price", result["stop_price"])

    table.add_row("Time in Force", result["time_in_force"])

    console.print()
    console.print(table)
    console.print()


def _interactive_mode(logger: logging.Logger):
    """Execute interactive CLI prompt sequence."""
    console.print(
        Panel(
            "[bold cyan]🤖 Interactive Order Placement[/bold cyan]\n"
            "Follow the prompts to place an order on Binance Futures Testnet.",
            border_style="cyan",
        )
    )

    symbol = Prompt.ask("[bold]Enter symbol[/bold]", default="BTCUSDT")
    side = Prompt.ask("[bold]Enter side[/bold]", choices=["BUY", "SELL"], default="BUY")
    order_type = Prompt.ask("[bold]Enter order type[/bold]", choices=["MARKET", "LIMIT", "STOP_MARKET"], default="MARKET")
    quantity = Prompt.ask("[bold]Enter quantity[/bold]")

    price = None
    stop_price = None

    if order_type in ("LIMIT", "STOP_MARKET"):
        price = Prompt.ask("[bold]Enter price[/bold]")
        price = float(price)

    if order_type == "STOP_MARKET":
        stop_price = Prompt.ask("[bold]Enter stop (trigger) price[/bold]")
        stop_price = float(stop_price)

    quantity = float(quantity)

    _print_order_summary(symbol, side, order_type, quantity, price, stop_price)

    if not Confirm.ask("[bold]Proceed with this order?[/bold]", default=True):
        console.print("[yellow]Order cancelled by user.[/yellow]")
        raise typer.Exit(code=0)

    _place_order(symbol, side, order_type, quantity, price, stop_price, logger)


def _place_order(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float | None,
    stop_price: float | None,
    logger: logging.Logger,
):
    """Orchestrate client session and order execution."""
    client = _get_client()
    order_manager = OrderManager(client)

    try:
        result = order_manager.place_order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            stop_price=stop_price,
        )

        _print_order_result(result)
        logger.info("Order completed successfully: ID=%s", result["order_id"])

    except ValidationError as e:
        console.print(f"\n[bold red]❌ Validation Error:[/bold red] {e}\n")
        logger.error("Validation failed: %s", e)
        raise typer.Exit(code=1)

    except BinanceAPIError as e:
        console.print(
            Panel(
                f"[bold red]❌ Binance API Error[/bold red]\n\n"
                f"Status Code: {e.status_code}\n"
                f"Error Code: {e.error_code}\n"
                f"Message: {e.error_message}",
                title="API Error",
                border_style="red",
            )
        )
        logger.error("API error: %s", e)
        raise typer.Exit(code=1)

    except NetworkError as e:
        console.print(
            Panel(
                f"[bold red]❌ Network Error[/bold red]\n\n{e}\n\n"
                f"[dim]Please check network connection and try again.[/dim]",
                title="Network Error",
                border_style="red",
            )
        )
        logger.error("Network error: %s", e)
        raise typer.Exit(code=1)

    except Exception as e:
        console.print(f"\n[bold red]❌ Unexpected Error:[/bold red] {e}\n")
        logger.exception("Unexpected error during order placement")
        raise typer.Exit(code=1)

    finally:
        client.close()


@app.command()
def main(
    symbol: str = typer.Option(None, "--symbol", "-s", help="Trading pair symbol (e.g., BTCUSDT)."),
    side: str = typer.Option(None, "--side", "-S", help="Order side: BUY or SELL."),
    order_type: str = typer.Option(None, "--type", "-t", help="Order type: MARKET, LIMIT, or STOP_MARKET."),
    quantity: float = typer.Option(None, "--quantity", "-q", help="Order quantity."),
    price: float = typer.Option(None, "--price", "-p", help="Order price (required for LIMIT orders)."),
    stop_price: float = typer.Option(None, "--stop-price", help="Stop trigger price (required for STOP_MARKET)."),
    interactive: bool = typer.Option(False, "--interactive", "-i", help="Run in interactive mode with guided prompts."),
    log_file: str = typer.Option(None, "--log-file", "-l", help="Custom log file name."),
):
    """
    Binance Futures Testnet Trading Bot CLI.
    """
    logger = setup_logging(log_file)

    console.print(
        Panel(
            "[bold bright_cyan]🤖 Binance Futures Testnet Trading Bot[/bold bright_cyan]\n"
            "[dim]Base URL: https://testnet.binancefuture.com[/dim]",
            border_style="bright_cyan",
        )
    )

    if interactive:
        _interactive_mode(logger)
        return

    missing = []
    if symbol is None:
        missing.append("--symbol / -s")
    if side is None:
        missing.append("--side / -S")
    if order_type is None:
        missing.append("--type / -t")
    if quantity is None:
        missing.append("--quantity / -q")

    if missing:
        console.print(
            f"\n[bold red]❌ Missing required options:[/bold red] {', '.join(missing)}\n"
            f"[dim]Use --interactive for guided prompts, or --help for usage info.[/dim]\n"
        )
        raise typer.Exit(code=1)

    _print_order_summary(symbol, side, order_type, quantity, price, stop_price)

    if not Confirm.ask("[bold]Proceed with this order?[/bold]", default=True):
        console.print("[yellow]Order cancelled by user.[/yellow]")
        raise typer.Exit(code=0)

    _place_order(symbol, side, order_type, quantity, price, stop_price, logger)


if __name__ == "__main__":
    app()
