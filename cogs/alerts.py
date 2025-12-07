from discord.ext import commands, tasks
import discord
from database import db_manager
from utils import data_fetcher
import asyncio

class Alerts(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.check_alerts.start()

    def cog_unload(self):
        self.check_alerts.cancel()

    @commands.command()
    async def alert(self, ctx, symbol: str, condition: str, price: float):
        """
        Set a price alert.
        Usage: .alert BTC > 100000 or .alert APP < 150
        Conditions: >, <, above, below
        """
        # normalize condition
        if condition in ['>', 'above', 'gain']:
            cond = 'above'
        elif condition in ['<', 'below', 'loss']:
            cond = 'below'
        else:
            await ctx.send("❌ Invalid condition. Use `>` or `<`.")
            return
            
        # Verify symbol
        data = await data_fetcher.get_ticker_details(symbol)
        if not data:
            await ctx.send(f"❌ Could not find data for **{symbol}**.")
            return

        official_symbol = data['symbol']
        current_price = data['price']
        
        # logical check
        if cond == 'above' and current_price >= price:
            await ctx.send(f"⚠️ **{official_symbol}** is already above ${price:,.2f} (Current: ${current_price:,.2f}).")
            return
        if cond == 'below' and current_price <= price:
            await ctx.send(f"⚠️ **{official_symbol}** is already below ${price:,.2f} (Current: ${current_price:,.2f}).")
            return
            
        await db_manager.add_alert(ctx.author.id, official_symbol, cond, price, ctx.channel.id)
        
        await ctx.send(f"✅ Alert set! I'll notify you when **{official_symbol}** goes **{cond} ${price:,.2f}**.")

    @commands.command()
    async def alerts(self, ctx):
        """List your active alerts."""
        alerts = await db_manager.get_user_alerts(ctx.author.id)
        if not alerts:
            await ctx.send("You have no active alerts.")
            return
            
        embed = discord.Embed(title="🔔 Active Alerts", color=discord.Color.gold())
        for a in alerts:
            cond_sym = ">" if a['condition'] == 'above' else "<"
            embed.add_field(
                name=f"{a['symbol']}", 
                value=f"Target: {cond_sym} ${a['target_price']:,.2f}", 
                inline=True
            )
        await ctx.send(embed=embed)

    @tasks.loop(minutes=2)
    async def check_alerts(self):
        alerts = await db_manager.get_all_alerts()
        if not alerts:
            return

        # Optimization: Group by symbol to batch fetch
        unique_symbols = list(set([a['symbol'] for a in alerts]))
        
        # Fetch all prices
        # We process in chunks of 10 to be safe
        chunk_size = 10
        for i in range(0, len(unique_symbols), chunk_size):
            chunk = unique_symbols[i:i+chunk_size]
            prices = await data_fetcher.get_prices_batch(chunk)
            
            # Check alerts against prices
            for a in alerts:
                if a['symbol'] in prices:
                    data = prices[a['symbol']]
                    if not data: continue
                    
                    current_price = data['price']
                    target_price = a['target_price']
                    a_id = a['rowid']
                    user_id = a['user_id']
                    triggered = False
                    
                    if a['condition'] == 'above' and current_price >= target_price:
                        triggered = True
                    elif a['condition'] == 'below' and current_price <= target_price:
                        triggered = True
                        
                    if triggered:
                        # Notify
                        user = self.bot.get_user(user_id)
                        channel = self.bot.get_channel(a['channel_id'])
                        
                        msg_content = (
                            f"🚨 **PRICE ALERT** 🚨\n"
                            f"**{a['symbol']}** has hit your target!\n"
                            f"Price: **${current_price:,.2f}** ({a['condition']} ${target_price:,.2f})"
                        )
                        
                        try:
                            # Try DM first as requested by privacy focus, or ping in channel?
                            # Usually alerts are urgent, so DM is good.
                            if user:
                                await user.send(msg_content)
                            elif channel:
                                await channel.send(f"<@{user_id}> {msg_content}")
                        except:
                            # Fallback to channel if DM fails
                            if channel:
                                await channel.send(f"<@{user_id}> {msg_content}")
                        
                        # Delete alert
                        await db_manager.delete_alert(a_id)

    @check_alerts.before_loop
    async def before_check_alerts(self):
        await self.bot.wait_until_ready()

async def setup(bot):
    await bot.add_cog(Alerts(bot))
