from discord.ext import commands
import discord
from utils import data_fetcher
import yfinance as yf
import asyncio

class News(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command()
    async def news(self, ctx, symbol: str):
        """
        Get latest news for a stock/crypto.
        Usage: .news AAPL
        """
        msg = await ctx.send(f"📰 Fetching news for **{symbol}**...")
        
        # We can use yfinance directly here or move logic to fetcher.
        # direct yfinance usage for news is simple.
        
        try:
            ticker = yf.Ticker(symbol)
            news_items = ticker.news
            
            if not news_items:
                await msg.edit(content=f"❌ No recent news found for **{symbol}**.")
                return

            embed = discord.Embed(title=f"📰 Latest News: {symbol.upper()}", color=discord.Color.dark_grey())
            
            count = 0
            for item in news_items:
                if count >= 3: break
                
                title = item.get('title')
                link = item.get('link')
                publisher = item.get('publisher')
                # thumbnail = item.get('thumbnail', {}).get('resolutions', [{}])[0].get('url')
                
                if title and link:
                    embed.add_field(
                        name=f"{publisher} • {title}", 
                        value=f"[Read Article]({link})", 
                        inline=False
                    )
                    count += 1
            
            if count == 0:
                 await msg.edit(content=f"❌ No news found for **{symbol}**.")
                 return

            await msg.edit(content="", embed=embed)
            
        except Exception as e:
            await msg.edit(content=f"❌ Error fetching news: {e}")

async def setup(bot):
    await bot.add_cog(News(bot))
