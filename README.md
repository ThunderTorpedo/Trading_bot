# Binance Futures Trading Bot

CLI app for placing orders on Binance Futures demo/testnet. Built with plain `requests` — no SDK.

## Setup

```bash
git clone <repo>
cd trading_bot

python -m venv .venv
.venv\Scripts\activate        # windows
# source .venv/bin/activate   # mac/linux

pip install -r requirements.txt

cp .env.example .env
# paste your API key + secret into .env
```

Get API credentials from [demo-fapi.binance.com](https://demo-fapi.binance.com) → API Management.

## Running

**Market order:**
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

**Limit order:**
```bash
python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.1 --price 3200
```

**Stop-limit order:**
```bash
python cli.py --symbol BTCUSDT --side SELL --type STOP --quantity 0.001 --price 65000 --stop-price 66000
```

**Interactive menu:**
```bash
python cli.py -i
```

## Project structure

```
trading_bot/
  bot/
    client.py         # REST client, HMAC signing
    orders.py         # order logic per type
    validators.py     # input validation
    logging_config.py # log setup
  cli.py              # entry point
  logs/               # created on first run
```

## Notes

- Logs go to `logs/bot_<timestamp>.log` — DEBUG level to file, WARNING+ to console
- STOP-LIMIT orders don't work on `demo-fapi.binance.com` (Binance error -4120). They work fine on `testnet.binancefuture.com`. To switch, change `BASE_URL` in `bot/client.py`
- Quantities need to match exchange precision — if you get a precision error, try fewer decimal places (0.001 not 0.0013)
