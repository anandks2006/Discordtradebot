from discord.ext import commands
import discord
import os
import asyncio
from database import db_manager
try:
    from webull import webull
except ImportError:
    webull = None

class BrokerSync(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.webull_client = None

    async def get_webull_client(self):
        if self.webull_client:
            return self.webull_client
            
        username = os.getenv("WEBULL_EMAIL")
        password = os.getenv("WEBULL_PASSWORD")
        trade_pin = os.getenv("WEBULL_PIN")
        
        if not username or not password:
            return None
            
        wb = webull()
        try:
            # Running login in thread as it might be blocking
            login_data = await asyncio.to_thread(wb.login, username, password)
            if 'accessToken' in login_data:
                # If trade pin is provided, verify it (needed for some details)
                if trade_pin:
                    await asyncio.to_thread(wb.get_trade_token, trade_pin)
                self.webull_client = wb
                return wb
            else:
                return None
        except Exception as e:
            print(f"Webull Login Error: {e}")
            return None

    @commands.command()
    async def sync(self, ctx, broker: str = "webull"):
        """
        Sync your portfolio with a broker.
        Usage: .sync webull
        Requires credentials in .env
        """
        broker = broker.lower()
        
        if broker == "webull":
            if webull is None:
                await ctx.send("❌ Webull library not installed.")
                return

            if not os.getenv("WEBULL_EMAIL"):
                await ctx.send("❌ Please set `WEBULL_EMAIL` and `WEBULL_PASSWORD` in your `.env` file.")
                return

            msg = await ctx.send("🔄 Connecting to Webull... (This may take a moment)")
            
            wb = await self.get_webull_client()
            if not wb:
                await msg.edit(content="❌ Failed to login to Webull. Check credentials or MFA settings.")
                return
            
            await msg.edit(content="🔄 Fetching positions...")
            
            try:
                positions = await asyncio.to_thread(wb.get_positions)
                # positions is usually a list of dicts
                
                count = 0
                for pos in positions:
                    # Webull returns keys like 'ticker', 'position' (qty), etc.
                    # Structure depends on library version but typically:
                    # {'ticker': {'symbol': 'AAPL', ...}, 'position': '10', ...}
                    try:
                        symbol = pos.get('ticker', {}).get('symbol')
                        qty = float(pos.get('position', 0))
                        
                        if symbol and qty > 0:
                            # Add to our local DB
                            # We treat sync as "add/update"
                            # Ideally we might want to clear old specific broker positions but we don't track source in DB yet.
                            # For now, let's just upsert/add. 
                            # NOTE: This might duplicate if run multiple times if we just 'add'.
                            # db_manager.add_position adds to existing.
                            
                            # To do a true sync, we should probably set the qty exactly?
                            # Our db_manager currently only has 'add_position' (increment) and 'remove'.
                            # We should add 'set_position'.
                            
                            # Let's assume we want to match:
                            # A simple way: delete all for this user and re-add all from broker?
                            # That is destructive if they have manual entries.
                            
                            # We use set_position to ensure the bot matches the broker exactly (no duplication on multiple syncs)
                            await db_manager.set_position(ctx.author.id, symbol, qty)
                            count += 1
                    except Exception as loop_e:
                        print(f"Error parsing position: {loop_e}")
                        continue
                
                embed = discord.Embed(title="✅ Webull Sync Complete", color=discord.Color.green())
                embed.description = f"Synced **{count}** positions from Webull account."
                await msg.edit(content="", embed=embed)
                
            except Exception as e:
                await msg.edit(content=f"❌ Error fetching positions: {e}")
        
        else:
            await ctx.send("❌ Unsupported broker. Currently supporting: `webull`")

async def setup(bot):
    await bot.add_cog(BrokerSync(bot))
