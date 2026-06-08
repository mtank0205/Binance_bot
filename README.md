# Binance Futures Testnet Trading Bot

A simplified Python trading bot for placing MARKET and LIMIT orders on **Binance Futures Testnet (USDT-M)**.

## Features

- Place **MARKET** and **LIMIT** orders
- Support **BUY** and **SELL** sides
- CLI with both **argument-based** and **interactive** modes
- Input validation with clear error messages
- Structured code: separate API client layer and CLI layer
- Comprehensive logging (requests, responses, errors) to `logs/trading_bot.log`
- Exception handling for API errors, network failures, and invalid inputs

## Setup

### 1. Get Binance Futures Testnet credentials

1. Go to https://testnet.binancefuture.com
2. Register / log in with your GitHub account
3. Generate API credentials (API Key + Secret Key)
4. Enable futures trading and USDT-M

### 2. Install dependencies

```bash
cd trading_bot
pip install -r requirements.txt
```

### 3. Set environment variables

```bash
# Windows (PowerShell)
$env:BINANCE_TESTNET_API_KEY="your_api_key_here"
$env:BINANCE_TESTNET_API_SECRET="your_api_secret_here"

# Mac / Linux
export BINANCE_TESTNET_API_KEY="your_api_key_here"
export BINANCE_TESTNET_API_SECRET="your_api_secret_here"
```

## Usage

### Interactive mode (recommended)

Run without arguments to enter the interactive prompt:

```bash
python cli.py
```

### Command-line mode

```bash
# MARKET order
python cli.py --symbol BTCUSDT --side BUY --type MARKET --qty 0.001

# LIMIT order
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --qty 0.001 --price 70000
```

## Project Structure

```
trading_bot/
  bot/
    __init__.py
    client.py        # Binance Futures API client wrapper
    orders.py        # Order placement logic
    validators.py    # Input validation functions
    logging_config.py
  cli.py             # CLI entry point
  logs/
    trading_bot.log  # Generated log file
  README.md
  requirements.txt
```

## Assumptions

- Trading on **USDT-M Futures** testnet only
- Quantity and price values must be valid for the selected symbol (lot size / tick size filters are not enforced — ensure your values are accepted by Binance)
- No position management or leverage setting (default 1x)
- No risk management (this is a simplified bot for demo purposes)
