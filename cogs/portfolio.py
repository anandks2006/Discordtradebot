from discord.ext import commands
import discord
from database import db_manager
from utils import data_fetcher

class Portfolio(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command()
    async def balance(self, ctx):
        """Check your current cash balance."""
        balance = await db_manager.get_user_balance(ctx.author.id)
        
        embed = discord.Embed(
            title="💳 Account Balance",
            color=discord.Color.blue()
        )
        embed.add_field(name="Cash Available", value=f"**${balance:,.2f}**")
        embed.set_footer(text=f"User: {ctx.author.display_name}", icon_url=ctx.author.avatar.url if ctx.author.avatar else None)
        
        await ctx.send(embed=embed)

    @commands.command()
    async def portfolio(self, ctx):
        """View your current stock portfolio."""
        pf = await db_manager.get_portfolio(ctx.author.id)
        balance = await db_manager.get_user_balance(ctx.author.id)
        
        if not pf:
            embed = discord.Embed(
                title="📂 Portfolio Empty",
                description="You don't own any stocks yet. Use `!buy <symbol> <qty>` to get started!",
                color=discord.Color.light_grey()
            )
            await ctx.send(embed=embed)
            return

        # Create main embed
        embed = discord.Embed(title=f"📈 {ctx.author.display_name}'s Portfolio", color=discord.Color.blurple())
        embed.set_thumbnail(url=ctx.author.avatar.url if ctx.author.avatar else None)
        
        total_value = 0
        symbols = [item['symbol'] for item in pf]
        current_data = await data_fetcher.get_prices_batch(symbols)
        
        portfolio_items = []
        
        for item in pf:
            sym = item['symbol']
            qty = item['quantity']
            avg = item['avg_price']
            
            # Get current price details
            curr_info = current_data.get(sym, {})
            curr_price = curr_info.get('price', avg)
            
            market_val = qty * curr_price
            total_value += market_val
            
            pl = (curr_price - avg) * qty
            pl_percent = ((curr_price - avg) / avg) * 100 if avg > 0 else 0
            
            pl_str = f"+${pl:,.2f}" if pl >= 0 else f"-${abs(pl):,.2f}"
            emoji = "🟢" if pl >= 0 else "🔴"
            
            portfolio_items.append(
                f"**{sym}** (x{qty})\n"
                f"Avg: `${avg:.2f}` • Curr: `${curr_price:.2f}`\n"
                f"{emoji} **{pl_str}** (`{pl_percent:+.2f}%`)\n"
            )

        # Split into chunks if too long (basic handling)
        description = "\n".join(portfolio_items)
        if len(description) > 4000:
            description = description[:3997] + "..."
            
        embed.description = description
        
        # Summary Fields
        total_net_worth = total_value + balance
        embed.add_field(name="💵 Cash Balance", value=f"${balance:,.2f}", inline=True)
        embed.add_field(name="🏢 Holdings Value", value=f"${total_value:,.2f}", inline=True)
        embed.add_field(name="💰 Net Worth", value=f"**${total_net_worth:,.2f}**", inline=False)
        
        embed.timestamp = discord.utils.utcnow()
        await ctx.send(embed=embed)

    @commands.command()
    async def buy(self, ctx, symbol: str, quantity: float):
        """Buy assets. Usage: !buy BTC 0.5"""
        if quantity <= 0:
            await ctx.send("Quantity must be positive.")
            return

        msg = await ctx.send(f"🔄 Processing purchase for **{quantity}** of **{symbol.upper()}**...")
        
        # 1. Get Price
        data = await data_fetcher.get_ticker_details(symbol)
        if not data:
            await msg.edit(content="❌ Could not fetch asset price.")
            return
            
        price = data['price']
        total_cost = price * quantity
        
        # 2. Check Balance
        balance = await db_manager.get_user_balance(ctx.author.id)
        if balance < total_cost:
            embed = discord.Embed(
                title="🚫 Insufficient Funds",
                description=f"You need **${total_cost:,.2f}** but only have **${balance:,.2f}**.",
                color=discord.Color.red()
            )
            await msg.edit(content="", embed=embed)
            return
            
        # 3. Execute Transaction
        try:
            await db_manager.update_user_balance(ctx.author.id, -total_cost)
            # Use data['ticker'] to ensure we store the correct symbol (e.g., BTC-USD)
            await db_manager.update_portfolio(ctx.author.id, data['symbol'], quantity, price, 'buy')
            
            embed = discord.Embed(title="✅ Buy Order Executed", color=discord.Color.green())
            embed.description = f"Purchased **{quantity}** of **{data['symbol']}**"
            embed.add_field(name="Price per Unit", value=f"${price:,.2f}", inline=True)
            embed.add_field(name="Total Cost", value=f"${total_cost:,.2f}", inline=True)
            embed.add_field(name="Remaining Cash", value=f"${balance - total_cost:,.2f}", inline=False)
            
            await msg.edit(content="", embed=embed)
        except Exception as e:
            await msg.edit(content=f"⚠️ Transaction failed: {e}")

    @commands.command()
    async def sell(self, ctx, symbol: str, quantity: float):
        """Sell assets. Usage: !sell BTC 0.05"""
        if quantity <= 0:
            await ctx.send("Quantity must be positive.")
            return

        msg = await ctx.send(f"🔄 Processing sale for **{quantity}** of **{symbol.upper()}**...")
        
        # 1. Get Price
        data = await data_fetcher.get_ticker_details(symbol)
        if not data:
            await msg.edit(content="❌ Could not fetch asset price.")
            return
            
        price = data['price']
        total_revenue = price * quantity
        
        # 2. Check Ownership & Execute
        try:
            await db_manager.update_portfolio(ctx.author.id, data['symbol'], quantity, price, 'sell')
            await db_manager.update_user_balance(ctx.author.id, total_revenue)
            new_balance = await db_manager.get_user_balance(ctx.author.id)
            
            embed = discord.Embed(title="✅ Sell Order Executed", color=discord.Color.orange())
            embed.description = f"Sold **{quantity}** of **{data['symbol']}**"
            embed.add_field(name="Price per Unit", value=f"${price:,.2f}", inline=True)
            embed.add_field(name="Total Revenue", value=f"${total_revenue:,.2f}", inline=True)
            embed.add_field(name="New Balance", value=f"${new_balance:,.2f}", inline=False)
            
            await msg.edit(content="", embed=embed)
        except ValueError as ve:
             await msg.edit(content=f"🚫 Error: {ve}")
        except Exception as e:
            await msg.edit(content=f"⚠️ Transaction failed: {e}")

async def setup(bot):
    await bot.add_cog(Portfolio(bot))
