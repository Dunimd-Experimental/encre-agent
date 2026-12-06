# Crypto

Queries real-time cryptocurrency prices and technical data via the CCXT unified exchange API.

## What it does

Uses the CCXT unified exchange API to support **multiple exchanges** (Binance by default) from one interface. It can fetch:

- **Real-time prices** for any supported trading pair.
- **OHLCV candles** — 1-hour candles over 24 periods by default, for trend analysis.
- **Alerts** — trigger conditions such as `Price > X`, `Price < X`, or a `Rise%` threshold.

CCXT normalizes exchange-specific quirks, so the same calls work across exchanges.

## How to use

Trigger on crypto price, candle, or alert questions. Specify the exchange (default Binance), the symbol/pair, and the timeframe. For alerts, describe the condition (`Price >`, `Price <`, `Rise%`) and the threshold.

## Configuration

Needs `ccxt` installed; exchange API keys configured for the target exchange (public market data usually needs none).

## Requirements

Bundled with Encre Agent; `ccxt` is installed on demand.
