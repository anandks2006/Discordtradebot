from discord.ext import commands
import discord
from utils import data_fetcher
from utils import chart_gen

class Stocks(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command()
    async def price(self, ctx, symbol: str):
        """Get the current price of a stock/crypto."""
        msg = await ctx.send(f"Fetching data for {symbol}...")
        
        data = await data_fetcher.get_ticker_details(symbol)
        
        # Search Fallback
        if not data:
            results = await data_fetcher.search_symbol(symbol)
            if results:
                suggestion_text = "\n".join([f"`{r['symbol']}` - {r['name']} ({r['exch']})" for r in results[:5]])
                embed = discord.Embed(
                    title="⚠️ Ambiguous Symbol / Not Found",
                    description=f"Could not find exact data for **{symbol}**. Did you mean:\n\n{suggestion_text}",
                    color=discord.Color.gold()
                )
                await msg.edit(content="", embed=embed)
            else:
                embed = discord.Embed(
                    title="❌ Error",
                    description=f"Could not find data for symbol: **{symbol.upper()}**",
                    color=discord.Color.red()
                )
                await msg.edit(content="", embed=embed)
            return

        is_positive = data['change'] >= 0
        color = discord.Color.green() if is_positive else discord.Color.red()
        arrow = "📈" if is_positive else "📉"
        
        embed = discord.Embed(title=f"{data['short_name']}", description=f"**{data['symbol']}** • {data['exchange']}", color=color)
        embed.set_thumbnail(url=f"https://s3-symbol-logo.tradingview.com/{data['symbol'].lower()}.svg") 
        
        if data['price'] < 0.01:
            price_fmt = f"{data['price']:.6f}"
            change_fmt = f"{data['change']:.6f}"
        else:
            price_fmt = f"{data['price']:,.2f}"
            change_fmt = f"{data['change']:.2f}"

        embed.add_field(
            name=f"💰 Price ({data['currency']})", 
            value=f"**{price_fmt}**", 
            inline=True
        )
        embed.add_field(
            name=f"{arrow} Change", 
            value=f"```diff\n{'+' if is_positive else ''}{change_fmt} ({data['change_percent']:.2f}%)\n```", 
            inline=True
        )
        embed.add_field(name="📊 Volume", value=f"{data['volume']:,}", inline=False)
        embed.add_field(name="⚖️ Market State", value=f"{data['market_state']}", inline=True)
        
        embed.set_footer(text=f"Requested by {ctx.author.display_name} • Data delayed ~15min for some exchanges", icon_url=ctx.author.avatar.url if ctx.author.avatar else None)
        embed.timestamp = discord.utils.utcnow()
        
        await msg.edit(content="", embed=embed)

    @commands.command(aliases=['c'])
    async def chart(self, ctx, symbol: str, period: str = "1mo", interval: str = "1d"):
        """
        Get a chart for a symbol. 
        Usage: .chart AAPL [period] [interval]
        Periods: 1d, 5d, 1mo, 3mo, 6mo, 1y, ytd, max
        """
        msg = await ctx.send(f"📊 Generating chart for **{symbol.upper()}** ({period})...")
        
        # Determine chart type based on duration (line for very long term might be cleaner, but candle is standard)
        chart_type = "candle"
        
        image_buf = await chart_gen.generate_chart(symbol, period, interval, chart_type)
        
        if not image_buf:
            await msg.edit(content=f"❌ Could not generate chart for **{symbol}**. Check symbol or try a different period.")
            return

        file = discord.File(image_buf, filename="chart.png")
        
        embed = discord.Embed(title=f"📉 Chart: {symbol.upper()}", color=discord.Color.dark_blue())
        embed.set_image(url="attachment://chart.png")
        embed.set_footer(text=f"Period: {period} | Interval: {interval}")
        
        from utils import ui
        view = ui.ChartView(symbol, period, interval, chart_type, user_id=ctx.author.id)
        
        await msg.delete() # Remove loading message
        await ctx.send(embed=embed, file=file, view=view)

async def setup(bot):
    await bot.add_cog(Stocks(bot))
