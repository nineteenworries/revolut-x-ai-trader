import asyncio
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from app.config import cfg
from app.market import fetch_closes
from app.strategy import signal
from app.paper import PaperPortfolio

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("trader")
portfolio = PaperPortfolio(cfg.starting_eur)
latest_price = 0.0
latest_signal = "HOLD"

def market_snapshot():
    global latest_price, latest_signal
    closes = fetch_closes()
    latest_price = closes[-1]
    latest_signal = signal(closes)
    portfolio.reset_day_if_needed(latest_price)
    return latest_price, latest_signal

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "REVOLUT TELEGRAM AI TRADER — modalità PAPER.\n"
        "Nessun ordine reale viene inviato. Usa /help per i comandi."
    )

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "/status — stato e ultimo prezzo\n/balance — saldo simulato\n"
        "/portfolio — posizione simulata\n/pause — pausa\n"
        "/resume — riprendi\n/settings — limiti configurati"
    )

async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        price, sig = market_snapshot()
        await update.message.reply_text(
            f"Modalità: PAPER\nMercato: {cfg.symbol}\nPrezzo: {price:.2f}\n"
            f"Segnale EMA: {sig}\nStato: {'PAUSA' if portfolio.state['paused'] else 'ATTIVO'}"
        )
    except Exception as e:
        await update.message.reply_text(f"Prezzo non disponibile: {e}")

async def balance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        price, _ = market_snapshot()
        s = portfolio.state
        await update.message.reply_text(
            f"EUR simulati: {s['eur']:.2f}\nValore crypto: {s['asset']*price:.2f}\n"
            f"Valore totale: {portfolio.value(price):.2f} EUR"
        )
    except Exception as e:
        await update.message.reply_text(f"Errore: {e}")

async def holdings(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        price, _ = market_snapshot()
        s = portfolio.state
        await update.message.reply_text(
            f"{cfg.symbol}\nQuantità: {s['asset']:.8f}\n"
            f"Valore: {s['asset']*price:.2f} EUR\nUltima azione: {s['last_action']}"
        )
    except Exception as e:
        await update.message.reply_text(f"Errore: {e}")

async def pause(update: Update, context: ContextTypes.DEFAULT_TYPE):
    portfolio.state["paused"] = True
    portfolio.save()
    await update.message.reply_text("Trading simulato in pausa.")

async def resume(update: Update, context: ContextTypes.DEFAULT_TYPE):
    portfolio.state["paused"] = False
    portfolio.save()
    await update.message.reply_text("Trading simulato ripreso.")

async def settings(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"Modalità: PAPER\nAcquisto per segnale: {cfg.trade_eur:.2f} EUR\n"
        f"Esposizione massima: {cfg.max_position_eur:.2f} EUR\n"
        f"Limite perdita giornaliera configurato: {cfg.max_daily_loss_eur:.2f} EUR\n"
        "Nota: il limite perdita è mostrato come configurazione; questa versione "
        "non abilita ordini reali."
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
                    msg = portfolio.buy(cfg.trade_eur, price, cfg.max_position_eur)
                    log.info(msg)
                elif sig == "SELL":
                    msg = portfolio.sell_all(price)
                    log.info(msg)
        except Exception:
            log.exception("Trading loop error")
        await asyncio.sleep(cfg.check_interval)

async def post_init(app: Application):
    app.create_task(trading_loop(app))

def main():
    if not cfg.telegram_token or "PASTE_" in cfg.telegram_token:
        raise RuntimeError("Set TELEGRAM_BOT_TOKEN in your hosting provider environment.")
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
