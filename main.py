import os
# Fix for protobuf compatibility issue with yliveticker
os.environ["PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION"] = "python"

import discord
from discord.ext import commands
import asyncio
from dotenv import load_dotenv
from database import db_manager
from utils.crypto_ws import crypto_ws

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user.name}")
    await db_manager.init_db()
    print("Database initialized.")
    
    # Start Global Crypto WebSocket
    crypto_ws.start()
    
    print("Bot is ready!")

@bot.command()
async def sync(ctx):
    """Sync commands to the current guild (Instant)."""
    # Copy global commands to this guild for instant testing
    ctx.bot.tree.copy_global_to(guild=ctx.guild)
    fmt = await ctx.bot.tree.sync(guild=ctx.guild)
    await ctx.send(f"Synced {len(fmt)} commands to this guild.")

async def load_extensions():
    cogs_dir = os.path.join(os.path.dirname(__file__), "cogs")
    for filename in os.listdir(cogs_dir):
        if filename.endswith(".py"):
            await bot.load_extension(f"cogs.{filename[:-3]}")
            print(f"Loaded extension: {filename}")

async def main():
    # Initialize DB before starting bot to prevent race conditions with background tasks
    await db_manager.init_db()
    print("Database initialized.")
    
    async with bot:
        await load_extensions()
        if not TOKEN:
            print("Error: DISCORD_TOKEN not found in .env. Please create a .env file with DISCORD_TOKEN=your_token_here")
            return
        await bot.start(TOKEN)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
