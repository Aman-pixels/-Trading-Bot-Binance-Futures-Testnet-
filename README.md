# Binance Futures Testnet CLI Trading Bot

A Python CLI tool for placing MARKET and LIMIT orders on Binance Futures Testnet (USDT-M).

## Objective

This application was built for the Python Developer trading bot task. It provides
a reusable CLI-based backend structure for placing orders on Binance Futures
Testnet with validation, logging, and exception handling.

## Folder Structure

```text
trading_bot/
  bot/
    __init__.py
    client.py
    orders.py
    validators.py
    logging_config.py
  cli.py
  requirements.txt
  README.md
```

## Features

- Places Binance Futures Testnet USDT-M orders
- Supports `MARKET` and `LIMIT` order types
- Supports both `BUY` and `SELL`
- Validates CLI input before sending requests
- Uses Binance Futures Testnet base URL: `https://testnet.binancefuture.com`
- Uses environment variables for API keys
- Signs Binance requests with HMAC SHA256
- Logs API requests, responses, and errors to `bot.log`
- Handles invalid input, missing credentials, API errors, and network failures

## Setup

1. Create and activate a virtual environment:

```bash
python -m venv .venv
.venv\Scripts\activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Set Binance Futures Testnet API credentials:

```bash
set BINANCE_API_KEY=your_testnet_api_key
set BINANCE_API_SECRET=your_testnet_api_secret
```

PowerShell:

```powershell
$env:BINANCE_API_KEY="your_testnet_api_key"
$env:BINANCE_API_SECRET="your_testnet_api_secret"
```

You can also create a local `.env` file in the `trading_bot` folder:

```text
BINANCE_API_KEY=your_testnet_api_key
BINANCE_API_SECRET=your_testnet_api_secret
```

The app also accepts these alternative variable names:

```text
BINANCE_FUTURES_API_KEY
BINANCE_FUTURES_API_SECRET
BINANCE_FUTURES_TESTNET_API_KEY
BINANCE_FUTURES_TESTNET_API_SECRET
```

Optional environment variables:

```bash
set BINANCE_FUTURES_BASE_URL=https://testnet.binancefuture.com
set BOT_LOG_FILE=bot.log
```

## API Key Access Note

This project requires valid Binance Futures Testnet API credentials to submit
real orders. API keys are intentionally not included in the repository and must
be provided through environment variables.

Do not commit `.env` or any file containing API secrets.

If valid credentials are unavailable, the app still runs and fails safely with a
clear missing-credentials error.

## Usage

Run commands from the `trading_bot` folder.

### MARKET BUY

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

### MARKET SELL

```bash
python cli.py --symbol BTCUSDT --side SELL --type MARKET --quantity 0.01
```

### LIMIT BUY

```bash
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.01 --price 60000
```

### LIMIT SELL

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 70000
```

## Expected CLI Output

On a successful order, the CLI prints:

```text
Order request summary
---------------------
Symbol:   BTCUSDT
Side:     BUY
Type:     MARKET
Quantity: 0.01

Submitting order...

Order response
--------------
orderId:     123456789
status:      FILLED
executedQty: 0.01
avgPrice:    65000.00

Final result: SUCCESS - order submitted.
```

If credentials are missing:

```text
Configuration error: Missing API keys. Set BINANCE_API_KEY and BINANCE_API_SECRET.

Final result: FAILURE - order was not submitted.
```

## Validation Rules

- `symbol` must be uppercase, e.g. `BTCUSDT`
- `side` must be `BUY` or `SELL`
- `type` must be `MARKET` or `LIMIT`
- `quantity` must be greater than `0`
- `price` is required only for `LIMIT` orders

Invalid input fails fast before any Binance API request is sent.

## Logging

The app writes logs to:

```text
bot.log
```

Logged events include:

- Order requests
- Binance responses
- Validation errors
- Network errors
- API errors

Log format:

```text
timestamp level message
```

## Required Log Files for Submission

The assignment asks for log files from at least one MARKET order and one LIMIT order.
This repository includes `bot.log` with one successful MARKET order and one
successful LIMIT order placed on Binance Futures Testnet.

Successful testnet orders generated:

```text
MARKET BUY BTCUSDT
orderId: 13061159926
status: FILLED
executedQty: 0.0100
avgPrice: 78200.000000

LIMIT BUY BTCUSDT
orderId: 13061160177
status: NEW
executedQty: 0.0000
avgPrice: 0.00
price: 76000.00
```

To generate a fresh log file, set your testnet credentials and run one command
for each order type:

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.01 --price 76000
```

Both requests and responses will be written to `bot.log`. Include that generated
`bot.log` file in your zip or GitHub submission after confirming both orders were
accepted by the testnet.

## Testnet Notes

- This tool is configured for Binance Futures Testnet usage.
- Default base URL: `https://testnet.binancefuture.com`
- Testnet API keys are separate from live Binance API keys.
- Do not use mainnet credentials for testing.
- MARKET orders may execute immediately depending on testnet liquidity.
- LIMIT orders may remain open with status `NEW`, which is still a successful
  order placement if Binance returns an `orderId`.

## Assumptions

- The user already has a Binance Futures Testnet account and valid API credentials.
- API credentials are provided through environment variables, not hardcoded.
- LIMIT orders use `GTC` as the default `timeInForce`.
- This app uses direct REST calls through `requests`, which is allowed by the task.
- Only `MARKET` and `LIMIT` were implemented because they are the required
  order types in the core task.

## Error Handling

The app handles:

- Invalid CLI input
- Missing API credentials
- Binance API errors
- Network failures
- Unexpected runtime errors

All errors are printed clearly to the terminal and written to `bot.log`.

## Project Evaluation Mapping

- Correctness: sends signed order requests to Binance Futures Testnet
- Code quality: split into client, order service, validators, logging config, and CLI
- Validation: strict validation for symbol, side, type, quantity, and price
- Error handling: custom exceptions for credentials, API errors, and network failures
- Logging quality: logs request payloads, responses, and errors
- README: includes setup, usage examples, assumptions, and testnet notes

## GitHub Submission Checklist

Include these files:

- `bot/`
- `cli.py`
- `README.md`
- `requirements.txt`
- `.env.example`
- `.gitignore`
- `bot.log`

Do not include:

- `.env`
- `__pycache__/`
- `.venv/` or `venv/`
