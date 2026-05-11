# Telegram Crypto Price Bot 🤖

> A simple but production-ready Telegram bot for fetching real-time cryptocurrency prices and market data.

## Features

- 💰 **Real-time prices** for 100+ cryptocurrencies via CoinGecko API
- 📊 **Market data**: 24h change, market cap, volume
- ⭐ **Favorites**: Save your watchlist with `/add BTC`
- 🔔 **Price alerts**: Set target prices (WIP)
- 🐳 **Whale alerts**: Track large transactions (WIP)
- 📈 **Charts**: Price history graphs

## Tech Stack

- **Python 3.10+**
- **aiogram 3.x** — modern async Telegram framework
- **httpx** — async HTTP client
- **SQLite** — lightweight database
- **Docker** — containerization

## Quick Start

### 1. Clone & Setup

```bash
git clone https://github.com/yourusername/telegram-crypto-bot.git
cd telegram-crypto-bot
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

### 2. Configure

Create `.env` file:

```env
BOT_TOKEN=your_telegram_bot_token
COIN_GECKO_API_KEY=your_api_key  # optional, free tier works
DB_PATH=crypto_bot.db
```

Get bot token from [@BotFather](https://t.me/BotFather)

### 3. Run

```bash
python bot.py
```

Or with Docker:

```bash
docker build -t crypto-bot .
docker run -d --env-file .env --name crypto-bot crypto-bot
```

## Commands

| Command | Description |
|---------|-------------|
| `/start` | Welcome message & help |
| `/price BTC` | Get current Bitcoin price |
| `/price ETH` | Get Ethereum price |
| `/top10` | Top 10 coins by market cap |
| `/add BTC` | Add to favorites |
| `/favs` | Show your favorites |
| `/alert BTC 50000` | Set price alert |

## Demo

```
User: /price BTC
Bot: 💰 Bitcoin (BTC)
     Price: $67,420.50
     24h: +2.34% 📈
     Market Cap: $1.32T
     Volume: $28.5B
```

## Project Structure

```
telegram-crypto-bot/
├── bot.py              # Main entry point
├── handlers/           # Command handlers
│   ├── __init__.py
│   ├── crypto.py       # Price commands
│   └── favorites.py    # Watchlist logic
├── services/           # Business logic
│   ├── __init__.py
│   ├── coingecko.py    # API client
│   └── database.py     # SQLite operations
├── models/             # Data models
│   └── __init__.py
├── config.py           # Configuration
├── requirements.txt
├── Dockerfile
├── .env.example
└── README.md
```

## Roadmap

- [x] Basic price fetching
- [x] Favorites/watchlist
- [x] Top 10 command
- [ ] Price alerts with background jobs
- [ ] Whale transaction alerts
- [ ] Price chart generation
- [ ] Multi-language support
- [ ] Web dashboard

## License

MIT

---

⭐ Star this repo if you find it useful!
