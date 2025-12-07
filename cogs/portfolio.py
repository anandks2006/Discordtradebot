from discord.ext import commands
import discord
from database import db_manager
from utils import data_fetcher

class Portfolio(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command()
    async def add(self, ctx, symbol: str, quantity: float):
        """Add a stock/crypto to your portfolio tracker. Usage: .add BTC 0.5"""
        if quantity <= 0:
            await ctx.send("❌ Quantity must be positive.")
            return

        msg = await ctx.send(f"🔍 Validating **{symbol}**...")

        # standardizing symbol
        data = await data_fetcher.get_ticker_details(symbol)
        if not data:
            await msg.edit(content=f"❌ Could not find data for **{symbol}**.")
            return

        # Use the "official" symbol from the data fetcher (e.g. BTC-USD instead of btc)
        official_symbol = data['symbol']
        
        await db_manager.add_position(ctx.author.id, official_symbol, quantity)
        
        embed = discord.Embed(title="✅ Position Added", color=discord.Color.green())
        embed.description = f"Added **{quantity}** of **{official_symbol}** to your portfolio."
        embed.set_footer(text=f"Current Price: ${data['price']:,.2f}")
        
        await msg.edit(content="", embed=embed)

    @commands.command()
    async def remove(self, ctx, symbol: str, quantity: float):
        """Remove a stock/crypto from your portfolio tracker. Usage: .remove BTC 0.2"""
        if quantity <= 0:
            await ctx.send("❌ Quantity must be positive.")
            return
            
        # We try to guess the symbol formatting if simple usage, but usually it's best to match DB.
        # Let's just try to upper() it first. 
        # A more robust way would be to check the DB for fuzzy matches, but simple is good for now.
        
        # We do need to handle the case where user stored 'BTC' but inadvertently meant 'BTC-USD' if we forced that earlier.
        # But my add command forces the official symbol. So the user might type 'btc' and we need to resolve it to 'BTC-USD' again to match the DB key.
        
        msg = await ctx.send(f"Processing removal for **{symbol}**...")
        
        # Resolve symbol to ensure we match what's in the DB
        data = await data_fetcher.get_ticker_details(symbol)
        if data:
            official_symbol = data['symbol']
        else:
            # If we can't look it up, maybe they added a custom one or the API is down? 
            # Fallback to simple uppercase
            official_symbol = symbol.upper()
            
        await db_manager.remove_position(ctx.author.id, official_symbol, quantity)
        
        embed = discord.Embed(title="✅ Position Removed", color=discord.Color.orange())
        embed.description = f"Removed **{quantity}** of **{official_symbol}** from your portfolio."
        
        await msg.edit(content="", embed=embed)

    @commands.command(aliases=['pf'])
    async def portfolio(self, ctx):
        """View your portfolio value based on real-time data."""
        pf = await db_manager.get_portfolio(ctx.author.id)
        
        if not pf:
            embed = discord.Embed(
                title="📂 Portfolio Empty",
                description="You aren't tracking any assets. Use `.add <symbol> <qty>` to start tracking!",
                color=discord.Color.light_grey()
            )
            await ctx.send(embed=embed)
            return

        msg = await ctx.send("🔄 Fetching real-time data for your portfolio...")

        # Extract symbols
        symbols = [item['symbol'] for item in pf]
        
        # Batch fetch prices
        # Note: get_prices_batch returns a dict keyed by symbol (and ticker)
        realtime_data = await data_fetcher.get_prices_batch(symbols)
        
        total_value = 0
        description_lines = []
        
        embed = discord.Embed(title=f"📈 {ctx.author.display_name}'s Portfolio", color=discord.Color.blurple())
        embed.set_thumbnail(url=ctx.author.avatar.url if ctx.author.avatar else None)
        
        for item in pf:
            sym = item['symbol']
            qty = item['quantity']
            
            # Find data
            data = realtime_data.get(sym)
            
            if data:
                price = data['price']
                value = price * qty
                total_value += value
                
                change_emoji = "📈" if data['change'] >= 0 else "📉"
                price_str = f"${price:,.2f}" if price >= 0.01 else f"${price:.6f}"
                value_str = f"${value:,.2f}"
                
                line = (
                    f"**{sym}** (x{qty:g})\n"
                    f"Price: `{price_str}` • Value: `{value_str}` {change_emoji}"
                )
                description_lines.append(line)
            else:
                # Could not fetch data
                description_lines.append(f"**{sym}** (x{qty:g})\n⚠️ Could not fetch price.")
                
        # Split into chunks if too long
        full_desc = "\n\n".join(description_lines)
        if len(full_desc) > 4000:
             full_desc = full_desc[:3997] + "..."
             
        embed.description = full_desc
        embed.add_field(name="💰 Total Portfolio Value", value=f"**${total_value:,.2f}**", inline=False)
        embed.set_footer(text="Values based on real-time market data.")
        embed.timestamp = discord.utils.utcnow()
        
        # Attach the interactive view
        from utils import ui
        view = ui.PortfolioView(ctx.author.id, pf)
        view.add_tickers()
        
        # Add connected wallets to the display
        wallets = await db_manager.get_wallets(ctx.author.id)
        if wallets:
            wallet_text = ""
            for w in wallets:
                addr = w['address']
                masked = f"{addr[:6]}...{addr[-4:]}"
                wallet_text += f"**{w['wallet_type'].upper()}**: `{masked}`\n"
            embed.add_field(name="🔗 Connected Wallets", value=wallet_text, inline=False)

        await msg.edit(content="", embed=embed, view=view)

    @commands.command()
    async def clearpf(self, ctx):
        """Clear your entire portfolio tracker."""
        await db_manager.delete_portfolio(ctx.author.id)
        await ctx.send("🗑️ Portfolio tracker cleared.")

async def setup(bot):
    await bot.add_cog(Portfolio(bot))
