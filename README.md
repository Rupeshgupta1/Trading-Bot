# Trading Bot - Binance Futures Testnet (USDT-M)

A simple Python CLI tool to place MARKET and LIMIT orders on Binance Futures Testnet.

## Project Structure

```
trading_bot/
  bot/
    __init__.py
    client.py        # Binance client wrapper (API calls, error handling)
    orders.py         # order placement logic (validation + client)
    validators.py     # input validation
    logging_config.py # logging setup
  cli.py               # CLI entry point
  logs/
    trading_bot.log    # created automatically when you run the bot
  README.md
  requirements.txt
```

## Setup

1. **Enable Demo Trading on your Binance account**
   Binance retired the old standalone testnet site (`testnet.binancefuture.com`)
   in favor of "Demo Trading," which lives inside your regular Binance account.
   Log in to https://www.binance.com (any login method — email, Google, Apple,
   etc. all work, since it's your normal account) and open **Binance Demo Trading**
   from the account/futures menu.

2. **Generate a Demo API Key**
   From within Demo Trading, go to the API Key Management page and generate a
   new Demo API Key + Secret. This key only works against the demo/testnet
   endpoints — it cannot place real orders or touch real funds.

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set your credentials as environment variables**

   Linux / macOS:
   ```bash
   export BINANCE_TESTNET_API_KEY="your_demo_api_key_here"
   export BINANCE_TESTNET_API_SECRET="your_demo_api_secret_here"
   ```

   Windows (PowerShell):
   ```powershell
   $env:BINANCE_TESTNET_API_KEY="your_demo_api_key_here"
   $env:BINANCE_TESTNET_API_SECRET="your_demo_api_secret_here"
   ```

   Credentials are never hard-coded in the source — the client reads them
   from the environment only.

## How to Run

**Market order:**
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

**Limit order:**
```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 60000
```

Each run prints:
- the order request summary
- the raw order response (orderId, status, executedQty, avgPrice)
- a clear success/failure message

Every request, response, and error is also written to `logs/trading_bot.log`.

## Assumptions

- Only MARKET and LIMIT order types are required by the task; both are implemented.
  LIMIT orders use `timeInForce=GTC` (Good-Til-Cancelled) since the task didn't
  specify a different time-in-force.
- Symbol validation is a basic pattern check (must end in `USDT`, e.g. `BTCUSDT`)
  rather than a live lookup against `exchangeInfo`, to keep the tool fast and
  usable without an extra network call before every order. Binance's own API
  will still reject an invalid/unknown symbol with a clear error, which the
  bot catches and logs.
- Quantity precision/lot-size rules (e.g. minimum step size per symbol) are
  enforced by Binance itself; the bot surfaces any resulting API error rather
  than duplicating exchange-specific precision rules client-side.
- This is a testnet/demo-only tool. `client.py` hard-codes the Futures Demo
  Trading base URL (`https://demo-fapi.binance.com`) rather than accepting a
  mainnet URL, since the task is scoped to testnet. Note: Binance retired the
  older `testnet.binancefuture.com` site in favor of Demo Trading in 2026;
  this project targets the current endpoint.

## Error Handling

- **Invalid input** (bad symbol, bad side/type, missing price for LIMIT, etc.)
  is caught by `validators.py` before any API call is made, so no wasted
  network calls happen on bad input.
- **API errors** (e.g. rejected order, invalid API key) are caught, logged
  with the Binance error code and message, and surfaced as a clean failure
  message.
- **Network failures** (timeouts, connection errors) are caught and logged
  the same way, so the CLI never crashes with a raw traceback.

## Bonus

(Optional — not implemented in this submission; core requirements were
prioritized given the 60-minute time estimate.)
