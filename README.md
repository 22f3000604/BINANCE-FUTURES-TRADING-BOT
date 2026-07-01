# 🤖 Binance Futures Testnet Trading Bot

A Python CLI trading bot for placing **Market**, **Limit**, and **Stop-Market** orders on the Binance Futures Testnet (USDT-M).

## Features

- **Market Orders** — Execute instantly at the current market price
- **Limit Orders** — Set a specific price to buy/sell
- **Stop-Market Orders** *(bonus)* — Trigger a market order when price hits a stop level
- **Interactive Mode** *(bonus)* — Guided prompts with validation and confirmation
- **Rich CLI Output** — Colored tables, panels, and formatted error messages
- **Structured Logging** — Dual output to file (DEBUG) and console (INFO)
- **Input Validation** — Catches errors early with clear, actionable messages
- **Exception Handling** — Graceful handling of API errors, network failures, and invalid input

## Project Structure

```
├── bot/
│   ├── __init__.py           # Package init + custom exceptions
│   ├── client.py             # Binance API client (HMAC-SHA256 signing, HTTP)
│   ├── orders.py             # Order placement logic (validate → execute → format)
│   ├── validators.py         # Input validation (symbol, side, type, qty, price)
│   └── logging_config.py     # Dual logging setup (file + console)
├── logs/                     # Auto-generated log files
├── cli.py                    # CLI entry point (Typer + Rich)
├── .env.example              # API credentials template
├── requirements.txt          # Python dependencies
└── README.md                 # This file
```

## Setup

### Prerequisites

- Python 3.10+
- Binance Futures Testnet account ([register here](https://testnet.binancefuture.com))

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/YOUR_USERNAME/BINANCE-FUTURES-TRADING-BOT.git
   cd BINANCE-FUTURES-TRADING-BOT
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure API credentials:**
   ```bash
   cp .env.example .env
   ```
   Edit `.env` and add your Binance Futures Testnet API key and secret:
   ```
   BINANCE_TESTNET_API_KEY=your_actual_api_key
   BINANCE_TESTNET_API_SECRET=your_actual_api_secret
   ```

## Usage

### CLI Mode (Flag-based)

```bash
# Market Buy Order
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

# Market Sell Order
python cli.py -s BTCUSDT -S SELL -t MARKET -q 0.001

# Limit Buy Order
python cli.py -s ETHUSDT -S BUY -t LIMIT -q 0.01 -p 2500

# Limit Sell Order
python cli.py -s BTCUSDT -S SELL -t LIMIT -q 0.001 -p 70000

# Stop-Market Sell Order (bonus)
python cli.py -s BTCUSDT -S SELL -t STOP_MARKET -q 0.001 --stop-price 60000

# Custom log file name
python cli.py -s BTCUSDT -S BUY -t MARKET -q 0.001 -l market_order.log
```

### Interactive Mode (Bonus)

```bash
python cli.py --interactive
```

This launches a guided prompt that walks you through each field:
- Symbol (default: BTCUSDT)
- Side (BUY/SELL)
- Order Type (MARKET/LIMIT/STOP_MARKET)
- Quantity
- Price (if applicable)
- Stop Price (if applicable)
- Confirmation before placing

### Help

```bash
python cli.py --help
```

## Example Output

### Successful Market Order

```
┌─────────────────────────────────────────────┐
│ 🤖 Binance Futures Testnet Trading Bot      │
│ Base URL: https://testnet.binancefuture.com │
└─────────────────────────────────────────────┘

  📋 Order Request Summary
 ──────────────────────────
  Symbol    BTCUSDT
  Side      BUY
  Type      MARKET
  Quantity  0.001

  Proceed with this order? [Y/n]: Y

  ✅ Order Placed Successfully
 ──────────────────────────────
  Order ID      123456789
  Symbol        BTCUSDT
  Side          BUY
  Type          MARKET
  Status        FILLED
  Quantity      0.001
  Executed Qty  0.001
  Avg Price     65432.10
```

## Assumptions

1. **Testnet only** — This bot is designed for the Binance Futures Testnet (`testnet.binancefuture.com`). Do NOT use with real funds.
2. **USDT-M futures** — Only USDT-margined futures pairs are supported (symbols ending in USDT).
3. **Single order mode** — The bot places one order per execution. It is not a continuous trading bot.
4. **No position management** — The bot places orders but does not manage or close existing positions.
5. **GTC default** — Limit orders default to Good Till Cancelled (GTC) time-in-force policy.
6. **Stop-Market** — For the bonus stop order type, I chose STOP_MARKET (triggers a market order at the stop price) as it's the most commonly used stop order on Binance Futures.

## Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| httpx | ≥0.27.0 | HTTP client for API requests |
| typer | ≥0.12.0 | CLI framework with type hints |
| rich | ≥13.0.0 | Beautiful terminal output |
| python-dotenv | ≥1.0.0 | Load .env file credentials |

## Logging

Logs are written to the `logs/` directory with dual output:

- **File** (DEBUG level): Full API request/response details for troubleshooting
- **Console** (INFO level): Clean, readable output

Log format: `YYYY-MM-DD HH:MM:SS | LEVEL | module | message`

Use `--log-file` to specify a custom log filename:
```bash
python cli.py -s BTCUSDT -S BUY -t MARKET -q 0.001 -l my_market_test.log
```
