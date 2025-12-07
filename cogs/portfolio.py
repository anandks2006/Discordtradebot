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
        await ctx.send(f"{ctx.author.mention}, your current balance is **${balance:,.2f}**")

    @commands.command()
    async def portfolio(self, ctx):
        """View your current stock portfolio."""
        pf = await db_manager.get_portfolio(ctx.author.id)
        
        if not pf:
            await ctx.send(f"{ctx.author.mention}, you don't own any stocks yet.")
            return

        embed = discord.Embed(title=f"{ctx.author.name}'s Portfolio", color=discord.Color.gold())
        
        total_value = 0
        
        # We might want to fetch current prices to show gain/loss, but for now let's just show ownership
        # To be fancy, let's fetch current prices
        symbols = [item['symbol'] for item in pf]
        current_data = await data_fetcher.get_prices_batch(symbols)
        
        for item in pf:
            sym = item['symbol']
            qty = item['quantity']
            avg = item['avg_price']
            
            curr_price = current_data.get(sym, {}).get('price', avg) # Fallback to avg if fetch fails
            curr_val = qty * curr_price
            total_value += curr_val
            
            pl = (curr_price - avg) * qty
            pl_percent = ((curr_price - avg) / avg) * 100 if avg > 0 else 0
            
            emoji = "📈" if pl >= 0 else "📉"
            
            embed.add_field(
                name=f"{sym} (x{qty})",
                value=f"Avg: ${avg:.2f} | Curr: ${curr_price:.2f}\nValue: ${curr_val:,.2f}\nP/L: {emoji} ${pl:,.2f} ({pl_percent:.2f}%)",
                inline=False
            )
            
        embed.set_footer(text=f"Total Portfolio Value: ${total_value:,.2f}")
        await ctx.send(embed=embed)

    @commands.command()
    async def buy(self, ctx, symbol: str, quantity: int):
        """Buy stocks. Usage: !buy AAPL 10"""
        if quantity <= 0:
            await ctx.send("Quantity must be positive.")
            return

        msg = await ctx.send(f"Processing purchase for {quantity} shares of {symbol}...")
        
        # 1. Get Price
        data = await data_fetcher.get_ticker_details(symbol)
        if not data:
            await msg.edit(content="Could not fetch stock price.")
            return
            
        price = data['price']
        total_cost = price * quantity
        
        # 2. Check Balance
        balance = await db_manager.get_user_balance(ctx.author.id)
        if balance < total_cost:
            await msg.edit(content=f"Insufficient funds. You need ${total_cost:,.2f} but have ${balance:,.2f}.")
            return
            
        # 3. Execute Transaction
        try:
            await db_manager.update_user_balance(ctx.author.id, -total_cost)
            await db_manager.update_portfolio(ctx.author.id, symbol, quantity, price, 'buy')
            await msg.edit(content=f"✅ Successfully bought **{quantity}** shares of **{data['symbol']}** at **${price:.2f}**.\nTotal Cost: ${total_cost:,.2f}\nRemaining Balance: ${balance - total_cost:,.2f}")
        except Exception as e:
            await msg.edit(content=f"Transaction failed: {e}")

    @commands.command()
    async def sell(self, ctx, symbol: str, quantity: int):
        """Sell stocks. Usage: !sell AAPL 10"""
        if quantity <= 0:
            await ctx.send("Quantity must be positive.")
            return

        msg = await ctx.send(f"Processing sale for {quantity} shares of {symbol}...")
        
        # 1. Get Price
        data = await data_fetcher.get_ticker_details(symbol)
        if not data:
            await msg.edit(content="Could not fetch stock price.")
            return
            
        price = data['price']
        total_revenue = price * quantity
        
        # 2. Check Ownership & Execute
        try:
            await db_manager.update_portfolio(ctx.author.id, symbol, quantity, price, 'sell')
            await db_manager.update_user_balance(ctx.author.id, total_revenue)
             # Get new balance for display
            new_balance = await db_manager.get_user_balance(ctx.author.id)
            
            await msg.edit(content=f"✅ Successfully sold **{quantity}** shares of **{data['symbol']}** at **${price:.2f}**.\nTotal Revenue: ${total_revenue:,.2f}\nNew Balance: ${new_balance:,.2f}")
        except ValueError as ve:
            await msg.edit(content=f"Error: {ve}")
        except Exception as e:
            await msg.edit(content=f"Transaction failed: {e}")

async def setup(bot):
    await bot.add_cog(Portfolio(bot))
