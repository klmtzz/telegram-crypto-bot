"""Telegram Crypto Price Bot

A production-ready bot for fetching cryptocurrency prices via CoinGecko API.
Built with aiogram 3.x, httpx, and SQLite.
"""

import asyncio
import logging
import os
from datetime import datetime

from aiogram import Bot, Dispatcher, F
from aiogram.enums import ParseMode
from aiogram.filters import Command
from aiogram.types import Message
from dotenv import load_dotenv

from services.coingecko import CoinGeckoService
from services.database import Database

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize services
bot = Bot(token=os.getenv("BOT_TOKEN"))
dp = Dispatcher()
cg = CoinGeckoService()
db = Database(os.getenv("DB_PATH", "crypto_bot.db"))


@dp.message(Command("start"))
async def cmd_start(message: Message):
    await message.answer(
        "🚀 <b>Crypto Price Bot</b>\n\n"
        "Get real-time cryptocurrency prices and market data.\n\n"
        "<b>Commands:</b>\n"
        "• /price &lt;coin&gt; — Get current price\n"
        "• /top10 — Top 10 by market cap\n"
        "• /add &lt;coin&gt; — Add to favorites\n"
        "• /favs — Show favorites\n\n"
        "Example: <code>/price BTC</code>",
        parse_mode=ParseMode.HTML,
    )


@dp.message(Command("price"))
async def cmd_price(message: Message):
    args = message.text.split(maxsplit=1)
    if len(args) < 2:
        await message.answer("❌ Usage: /price BTC")
        return

    coin = args[1].strip().lower()
    
    # Show loading
    loading = await message.answer(f"🔍 Fetching {coin.upper()}...")
    
    try:
        data = await cg.get_price(coin)
        if not data:
            await loading.edit_text(f"❌ Coin '{coin.upper()}' not found.")
            return

        price = data.get("usd", 0)
        change_24h = data.get("usd_24h_change", 0)
        mcap = data.get("usd_market_cap", 0)
        volume = data.get("usd_24h_vol", 0)

        change_emoji = "📈" if change_24h >= 0 else "📉"
        change_sign = "+" if change_24h >= 0 else ""

        await loading.edit_text(
            f"💰 <b>{coin.upper()}</b>\n\n"
            f"Price: <b>${price:,.2f}</b>\n"
            f"24h: {change_sign}{change_24h:.2f}% {change_emoji}\n"
            f"Market Cap: ${mcap:,.0f}\n"
            f"Volume 24h: ${volume:,.0f}\n\n"
            f"<i>Updated: {datetime.now().strftime('%H:%M:%S')}</i>"
        )
    except Exception as e:
        logger.error(f"Error fetching price: {e}")
        await loading.edit_text("❌ Error fetching data. Please try again.")


@dp.message(Command("top10"))
async def cmd_top10(message: Message):
    loading = await message.answer("🔍 Fetching top 10...")
    
    try:
        coins = await cg.get_top_coins(limit=10)
        if not coins:
            await loading.edit_text("❌ Error fetching data.")
            return

        lines = ["🏆 <b>Top 10 Cryptocurrencies</b>\n"]
        for i, coin in enumerate(coins, 1):
            symbol = coin.get("symbol", "").upper()
            price = coin.get("current_price", 0)
            change = coin.get("price_change_percentage_24h", 0)
            change_emoji = "🟢" if change >= 0 else "🔴"
            lines.append(
                f"{i}. <b>{symbol}</b> — ${price:,.2f} "
                f"({change:+.2f}%) {change_emoji}"
            )

        await loading.edit_text("\n".join(lines), parse_mode=ParseMode.HTML)
    except Exception as e:
        logger.error(f"Error fetching top 10: {e}")
        await loading.edit_text("❌ Error fetching data.")


@dp.message(Command("add"))
async def cmd_add(message: Message):
    args = message.text.split(maxsplit=1)
    if len(args) < 2:
        await message.answer("❌ Usage: /add BTC")
        return

    coin = args[1].strip().upper()
    user_id = message.from_user.id

    try:
        # Verify coin exists
        data = await cg.get_price(coin.lower())
        if not data:
            await message.answer(f"❌ Coin '{coin}' not found.")
            return

        db.add_favorite(user_id, coin)
        await message.answer(f"✅ Added <b>{coin}</b> to your favorites!", parse_mode=ParseMode.HTML)
    except Exception as e:
        logger.error(f"Error adding favorite: {e}")
        await message.answer("❌ Error adding to favorites.")


@dp.message(Command("favs"))
async def cmd_favs(message: Message):
    user_id = message.from_user.id
    favorites = db.get_favorites(user_id)

    if not favorites:
        await message.answer("📭 No favorites yet. Use /add BTC to add coins.")
        return

    lines = ["⭐ <b>Your Favorites</b>\n"]
    for coin in favorites:
        lines.append(f"• {coin}")
    lines.append("\nUse /price &lt;coin&gt; to get current price.")

    await message.answer("\n".join(lines), parse_mode=ParseMode.HTML)


async def main():
    logger.info("Starting bot...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
