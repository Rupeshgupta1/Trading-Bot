# Trading Bot - Binance Futures Testnet

A Python CLI tool that places Market and Limit orders on Binance Futures Testnet (USDT-M).

## What's in this repo
trading_bot/
bot/
client.py - talks to Binance API, handles errors
orders.py - validates input then places the order
validators.py - checks user input before anything is sent
logging_config.py - sets up logging to file
cli.py - run this file to use the bot
logs/
trading_bot.log - gets created the first time you run it
requirements.txt
## Setup

**1. Get access to Binance Demo Trading**

Binance used to have a separate testnet site, but they shut that down and moved everything into "Demo Trading" inside your normal Binance account. So just log into binance.com like you normally would (Google login works fine), then look for Demo Trading in the menu.

**2. Create an API key**

Inside Demo Trading, go to API Management and generate a new key. Copy both the API key and the secret somewhere safe right away — the secret only shows once.

**3. Install the required packages**
pip install -r requirements.txt
If pip doesn't work, try `pip3` or `python3 -m pip install -r requirements.txt`

**4. Add your API key and secret as environment variables**

Mac/Linux:
export BINANCE_TESTNET_API_KEY="your_key"
export BINANCE_TESTNET_API_SECRET="your_secret"

Windows (PowerShell):
$env:BINANCE_TESTNET_API_KEY="your_key"
$env:BINANCE_TESTNET_API_SECRET="your_secret"

The key never goes inside the code anywhere — it only reads from these environment variables.

## How to run it

Market order:

python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
Limit order:

Every time you run it, you'll see:
- what order you're about to place
- what Binance sent back (order id, status, filled quantity, average price)
- whether it worked or not

Everything also gets saved to `logs/trading_bot.log`, so you have a record of every order and every error.

## A few notes on how I built this

- Only Market and Limit orders were required, so that's what's implemented. Limit orders use GTC (good till cancelled) since nothing else was specified.
- Symbol check is a simple pattern match (has to end in USDT) instead of pinging Binance's exchange info endpoint every time — keeps it fast. If someone types a symbol that doesn't actually exist, Binance's own API will reject it and the bot logs that error properly.
- I didn't try to duplicate Binance's quantity/price precision rules on my end — Binance already enforces that, and the bot catches whatever error comes back.
- This only works with the testnet/demo environment, not real trading — the base URL is locked to Binance's demo API (`demo-fapi.binance.com`). Worth mentioning: this changed recently since Binance retired their old `testnet.binancefuture.com` setup, so this project is built for the current version.

## Error handling

- Bad input (wrong symbol, missing price on a limit order, etc.) gets caught before any request is even sent to Binance.
- If Binance rejects the order for any reason, the error message and code get logged and shown clearly instead of the program just crashing.
- Same thing for network issues — if the connection fails, it's caught and logged instead of throwing a raw error.

## Bonus feature

Didn't get to this one — focused on making sure the core stuff (both order types, validation, logging, error handling) was solid and actually tested against the real testnet within the time given.git add README.md
git commit -m "Simplify README"
git push