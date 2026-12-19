# REVOLUT TELEGRAM AI TRADER — safe starter

This is a **paper-trading starter project** controlled through Telegram. It does not place real orders.
It uses public market prices from Binance via CCXT and simulates buys/sells in a local paper portfolio.

## Important
- `TRADING_MODE=paper` is enforced. There is no live-order implementation in this starter.
- It does **not** connect to your standard Revolut app or Revolut X yet.
- Do not paste API keys, Telegram tokens, passwords, or recovery codes into ChatGPT or GitHub.
- A strategy signal is not a guarantee of profit. Crypto can lose value rapidly.

## Telegram commands
- `/start` — help
- `/status` — bot and strategy status
- `/balance` — simulated EUR and crypto balances
- `/portfolio` — simulated holdings
- `/pause` — pause simulated trading
- `/resume` — resume simulated trading
- `/settings` — show configured risk limits
- `/help` — command list

The worker checks the configured market periodically. It uses a simple EMA crossover as an educational example, not a proven profitable strategy.

## Deploy from an iPhone using GitHub + Render
1. Download and unzip this project.
2. Open your GitHub repository `revolut-x-ai-trader` in Safari.
3. Upload the files from the unzipped folder (GitHub mobile may be limited; if multi-file upload is unavailable, use GitHub's website in Safari with **Request Desktop Website**).
4. On Render, create a **Background Worker** from this GitHub repository.
5. Set the environment variables listed in `.env.example` in Render's Environment page.
6. Deploy. The Telegram bot should respond after deployment.

## Environment variables
Copy the names from `.env.example` into Render. Set `TELEGRAM_BOT_TOKEN` using the token from BotFather.
Never commit `.env` or any secret values.

## Before any real-money integration
A separate implementation and review are required against the current official Revolut X API documentation, including account eligibility, signing/authentication, order types, precision/minimums, rate limits, and withdrawal/trading permissions. This project intentionally contains no real-money order code.
