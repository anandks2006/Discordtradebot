from discord.ext import commands
import discord
from utils import data_fetcher

class Stocks(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command()
    async def price(self, ctx, symbol: str):
        """Get the current price of a stock."""
        msg = await ctx.send(f"Fetching data for {symbol}...")
        
        data = await data_fetcher.get_ticker_details(symbol)
        
        if not data:
            await msg.edit(content=f"Could not find data for symbol: {symbol}")
            return

        embed = discord.Embed(title=f"{data['symbol']} Price Details", color=discord.Color.green() if data['change'] >= 0 else discord.Color.red())
        embed.add_field(name="Price", value=f"${data['price']:.2f}", inline=True)
        embed.add_field(name="Change", value=f"${data['change']:.2f} ({data['change_percent']:.2f}%)", inline=True)
        embed.add_field(name="Volume", value=f"{data['volume']:,}", inline=False)
        
        await msg.edit(content="", embed=embed)

async def setup(bot):
    await bot.add_cog(Stocks(bot))
