# Binance Futures Testnet – Trading Bot

A lightweight Python CLI tool to place **Market**, **Limit**, and **Stop-Market** orders on the [Binance Futures Testnet](https://testnet.binancefuture.com) (USDT-M). Built with clean layered architecture, structured logging, and strict input validation.

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance REST API wrapper
│   ├── orders.py          # Order placement logic & data classes
│   ├── validators.py      # Input validation
│   ├── logging_config.py  # Logger setup (file + console)
│   └── cli.py             # CLI entry point (argparse)
├── logs/                  # Auto-created – log files land here
├── README.md
└── requirements.txt
```

---

## Setup

### 1. Prerequisites

- Python 3.9+
- A Binance Futures **Testnet** account → [testnet.binancefuture.com](https://testnet.binancefuture.com)

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Generate Testnet API credentials

1. Log in to [testnet.binancefuture.com](https://testnet.binancefuture.com).
2. Go to **Account → API Management** and create a new key pair.
3. Copy the **API Key** and **Secret Key**.

### 4. Export credentials as environment variables

```bash
export BINANCE_API_KEY="your_api_key_here"
export BINANCE_API_SECRET="your_secret_key_here"
```

> On Windows (PowerShell):
> ```powershell
> $env:BINANCE_API_KEY = "your_api_key_here"
> $env:BINANCE_API_SECRET = "your_secret_key_here"
> ```

---

## How to Run

Run the bot from the **project root** (`Binance Trading Bot/`):

```bash
python -m bot.cli [options]
```

### Options

| Flag | Short | Required | Description |
|------|-------|----------|-------------|
| `--symbol` | `-s` | ✅ | Trading pair, e.g. `BTCUSDT` |
| `--side` | | ✅ | `BUY` or `SELL` |
| `--type` | `-t` | ✅ | `MARKET`, `LIMIT`, or `STOP_MARKET` |
| `--quantity` | `-q` | ✅ | Order size in base asset units |
| `--price` | `-p` | ⚠️ LIMIT | Limit price |
| `--stop-price` | | ⚠️ STOP_MARKET | Stop trigger price |
| `--time-in-force` | | | `GTC` (default) / `IOC` / `FOK` |

---

## Examples

### Market BUY – 0.001 BTC

```bash
python -m bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

**Output:**
```
╔══════════════════════════════════════════════╗
║   Binance Futures Testnet  –  Trading Bot   ║
╚══════════════════════════════════════════════╝
────────────────────────────────────────────────
  ORDER REQUEST
────────────────────────────────────────────────
  Symbol    : BTCUSDT
  Side      : BUY
  Type      : MARKET
  Quantity  : 0.001
────────────────────────────────────────────────

Proceed with this order? [y/N]: y

Submitting order…

────────────────────────────────────────────────
  ORDER RESULT
────────────────────────────────────────────────
  ✓ Order placed successfully!
  Order ID     : 3423648973
  Status       : FILLED
  Executed Qty : 0.001
  Avg Price    : 67450.30
────────────────────────────────────────────────
```

---

### Limit SELL – 0.01 ETH at $3,500

```bash
python -m bot.cli --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 3500
```

---

### Stop-Market BUY – 0.001 BTC at $65,000 stop

```bash
python -m bot.cli --symbol BTCUSDT --side BUY --type STOP_MARKET --quantity 0.001 --stop-price 65000
```

---

## Logging

Logs are written to `logs/trading_bot_YYYYMMDD.log` automatically.

Each log entry captures:
- API request parameters (redacted signature)
- Full API responses
- Validation failures
- Network errors and API error codes

**Log format:**
```
2025-07-10 14:23:01 | DEBUG    | client | GET https://testnet.binancefuture.com/fapi/v1/order | params=...
2025-07-10 14:23:02 | INFO     | orders | Order response: {'orderId': 342364897, 'status': 'FILLED', ...}
```

---

## Assumptions

1. **Testnet only** – the base URL is hardcoded to `https://testnet.binancefuture.com`. Do **not** use real credentials.
2. **USDT-M futures** – all orders are placed on USDT-margined perpetual contracts.
3. **Leverage & margin mode** are assumed to be pre-configured on the testnet dashboard (not set via API).
4. **Minimum quantity** depends on the symbol (Binance filter rules). If an order fails with `LOT_SIZE` error, increase the quantity.
5. **Credentials via environment variables** – the bot never reads keys from files or CLI flags to avoid accidental exposure.

---

## Error Handling

| Scenario | Behavior |
|----------|----------|
| Missing API keys | Prints clear instructions and exits with code 1 |
| Invalid symbol/side/type | `ValidationError` printed before any API call |
| Price missing for LIMIT | `ValidationError` before submission |
| Binance API error (e.g. -1121) | Error code + message logged and displayed |
| Network timeout / connection error | Exception caught, error logged, exits gracefully |

---

## Dependencies

```
requests>=2.31.0
```

No third-party Binance SDK is used – all API calls are plain HTTPS requests with HMAC-SHA256 signing, making the codebase easy to audit and extend.
