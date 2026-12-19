import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class Config:
    telegram_token: str = os.getenv("TELEGRAM_BOT_TOKEN", "")
    allowed_user_id: str = os.getenv("TELEGRAM_ALLOWED_USER_ID", "")
    trading_mode: str = os.getenv("TRADING_MODE", "paper").lower()
    exchange_id: str = os.getenv("EXCHANGE_ID", "binance")
    symbol: str = os.getenv("SYMBOL", "BTC/EUR")
    check_interval: int = int(os.getenv("CHECK_INTERVAL_SECONDS", "60"))
    starting_eur: float = float(os.getenv("STARTING_EUR", "80"))
    trade_eur: float = float(os.getenv("TRADE_EUR", "5"))
    max_position_eur: float = float(os.getenv("MAX_POSITION_EUR", "40"))
    max_daily_loss_eur: float = float(os.getenv("MAX_DAILY_LOSS_EUR", "5"))

cfg = Config()

if cfg.trading_mode != "paper":
    raise RuntimeError("Only TRADING_MODE=paper is supported by this starter.")
if cfg.trade_eur <= 0 or cfg.max_position_eur <= 0 or cfg.max_daily_loss_eur < 0:
    raise RuntimeError("Risk settings must be positive (daily loss may be zero).")
