import asyncio
import logging
from functools import wraps
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from app.config import cfg
from app.market import fetch_closes
from app.strategy import signal
from app.paper import PaperPortfolio

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("trader")
portfolio = PaperPortfolio(cfg.starting_eur)

def owner_only(func):
    @wraps(func)
    async def wrapped(update: Update, context: ContextTypes.DEFAULT_TYPE):
        allowed = cfg.allowed_user_id
        user = update.effective_user
        if not allowed or not user or str(user.id) != str(allowed):
            if update.effective_message:
                await update.effective_message.reply_text(
                    "Accesso non autorizzato. Chiedi al proprietario di configurare il tuo ID."
                )
            return
        return await func(update, context)
    return wrapped

def market_snapshot():
    closes = fetch_closes()
    price = closes[-1]
    sig = signal(closes)
    portfolio.reset_day_if_needed(price)
    return price, sig

@owner_only
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.effective_message.reply_text(
        "REVOLUT TELEGRAM AI TRADER — modalità PAPER.\n"
        "Nessun ordine reale viene inviato. Usa /help per i comandi."
    )

@owner_only
async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.effective_message.reply_text(
        "/status — stato e ultimo prezzo\n/balance — saldo simulato\n"
        "/portfolio — posizione simulata\n/pause — pausa\n"
        "/resume — riprendi\n/settings — limiti configurati"
    )

@owner_only
async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        price, sig = market_snapshot()
        await update.effective_message.reply_text(
            f"Modalità: PAPER\nMercato: {cfg.symbol}\nPrezzo: {price:.2f}\n"
            f"Segnale EMA: {sig}\nStato: {'PAUSA' if portfolio.state['paused'] else 'ATTIVO'}"
        )
    except Exception as e:
        await update.effective_message.reply_text(f"Prezzo non disponibile: {e}")

@owner_only
async def balance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        price, _ = market_snapshot()
        s = portfolio.state
        await update.effective_message.reply_text(
            f"EUR simulati: {s['eur']:.2f}\nValore crypto: {s['asset']*price:.2f}\n"
            f"Valore totale: {portfolio.value(price):.2f} EUR"
        )
    except Exception as e:
        await update.effective_message.reply_text(f"Errore: {e}")

@owner_only
async def holdings(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        price, _ = market_snapshot()
        s = portfolio.state
        await update.effective_message.reply_text(
            f"{cfg.symbol}\nQuantità: {s['asset']:.8f}\n"
            f"Valore: {s['asset']*price:.2f} EUR\nUltima azione: {s['last_action']}"
        )
    except Exception as e:
        await update.effective_message.reply_text(f"Errore: {e}")

@owner_only
async def pause(update: Update, context: ContextTypes.DEFAULT_TYPE):
    portfolio.state["paused"] = True
    portfolio.save()
    await update.effective_message.reply_text("Trading simulato in pausa.")

@owner_only
async def resume(update: Update, context: ContextTypes.DEFAULT_TYPE):
    portfolio.state["paused"] = False
    portfolio.save()
    await update.effective_message.reply_text("Trading simulato ripreso.")

@owner_only
async def settings(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.effective_message.reply_text(
        f"Modalità: PAPER\nAcquisto per segnale: {cfg.trade_eur:.2f} EUR\n"
        f"Esposizione massima: {cfg.max_position_eur:.2f} EUR\n"
        f"Limite perdita giornaliera configurato: {cfg.max_daily_loss_eur:.2f} EUR\n"
        "Questa versione simula le operazioni e non invia ordini reali."
    )

async def trading_loop(app: Application):
    while True:
        try:
            price, sig = market_snapshot()
            s = portfolio.state
            day_start = float(s.get("day_start_value", cfg.starting_eur))
            daily_loss = day_start - portfolio.value(price)
            if daily_loss >= cfg.max_daily_loss_eur and cfg.max_daily_loss_eur > 0:
                s["paused"] = True
                portfolio.save()
            if not s["paused"]:
                if sig == "BUY":
                    log.info(portfolio.buy(cfg.trade_eur, price, cfg.max_position_eur))
                elif sig == "SELL":
                    log.info(portfolio.sell_all(price))
        except Exception:
            log.exception("Trading loop error")
        await asyncio.sleep(cfg.check_interval)

async def post_init(app: Application):
    app.create_task(trading_loop(app))

def main():
    if not cfg.telegram_token or "PASTE_" in cfg.telegram_token:
        raise RuntimeError("Set TELEGRAM_BOT_TOKEN in hosting provider environment.")
    if not cfg.allowed_user_id:
        raise RuntimeError("Set TELEGRAM_ALLOWED_USER_ID in hosting provider environment.")
    app = Application.builder().token(cfg.telegram_token).post_init(post_init).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("status", status))
    app.add_handler(CommandHandler("balance", balance))
    app.add_handler(CommandHandler("portfolio", holdings))
    app.add_handler(CommandHandler("pause", pause))
    app.add_handler(CommandHandler("resume", resume))
    app.add_handler(CommandHandler("settings", settings))
    app.run_polling()

if __name__ == "__main__":
    main()
