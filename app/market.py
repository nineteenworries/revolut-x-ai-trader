import ccxt
from app.config import cfg

def get_exchange():
    exchange_class = getattr(ccxt, cfg.exchange_id, None)
    if exchange_class is None:
        raise RuntimeError(f"Unsupported exchange: {cfg.exchange_id}")
    return exchange_class({"enableRateLimit": True})

def fetch_closes(limit=60):
    exchange = get_exchange()
    candles = exchange.fetch_ohlcv(cfg.symbol, timeframe="5m", limit=limit)
    if not candles:
        raise RuntimeError("No market candles received.")
    return [float(c[4]) for c in candles]
