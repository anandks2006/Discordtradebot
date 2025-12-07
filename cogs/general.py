from discord.ext import commands
import discord
import time

class General(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command()
    async def ping(self, ctx):
        """Check the bot's latency."""
        start_time = time.time()
        message = await ctx.send("Testing Ping...")
        end_time = time.time()
        
        await message.edit(content=f"Pong! :ping_pong:\nLatency: {round(self.bot.latency * 1000)}ms\nAPI: {round((end_time - start_time) * 1000)}ms")

        embed = discord.Embed(
            title="💎 Crypto Trade Terminal",
            description="Real-time cryptocurrency tracking.",
            color=discord.Color.dark_theme()
        )
        
        embed.set_thumbnail(url=self.bot.user.avatar.url if self.bot.user.avatar else None)
        
        embed.add_field(
            name="🛠 System", 
            value="`.ping` - Latency Check\n`.help` - Command List", 
            inline=False
        )
        embed.add_field(
            name="📊 Market", 
            value="`.price <coin>` - Real-time Data (e.g. `.price BTC`)\n`.chart <coin>` - Candle Chart", 
            inline=False
        )
        embed.add_field(
             name="💼 Portfolio Tracker",
             value=(
                 "`.add <symbol> <qty>` - Add to tracker (e.g. `.add TSLA 2`)\n"
                 "`.remove <symbol> <qty>` - Remove from tracker\n"
                 "`.portfolio` - View real-time value of your assets\n"
                 "`.connect` - Connect Wallets (Crypto) or Accounts\n"
                 "`.clearpf` - Reset your portfolio"
             ),
             inline=False
        )
        
        embed.set_footer(text="Crypto Trade Terminal • v1.0")
        
        await ctx.send(embed=embed)

    @commands.command()
    async def gas(self, ctx):
        """Check current crypto gas fees."""
        # Simple heuristic or static message since we don't have an API key for Etherscan in this env context
        # Ideally we would fetch from https://api.etherscan.io/api?module=gastracker&action=gasoracle
        # But let's check if we can get it via a public no-auth endpoint or scrape.
        # For reliability without keys, we might fallback to just a "Check here" or rough estimate?
        # Actually, let's use a free public aggregated endpoint if available.
        # Beaconcha.in usually has one.
        
        await ctx.send("⛽ **Gas Tracker**\nFetching live data capability is currently limited without API keys.\n\n**Estimates:**\n🟢 Low: ~15 gwei\n🟡 Avg: ~20 gwei\n🔴 High: ~30 gwei")

    @commands.command()
    async def calc(self, ctx, entry: float, exit_price: float, amount: float = 1):
        """
        Calculate Profit/Loss.
        Usage: .calc <entry> <exit> <amount>
        """
        cost = entry * amount
        revenue = exit_price * amount
        profit = revenue - cost
        percent = ((exit_price - entry) / entry) * 100
        
        color = discord.Color.green() if profit >= 0 else discord.Color.red()
        
        embed = discord.Embed(title="🧮 Profit Calculator", color=color)
        embed.add_field(name="Entry", value=f"${entry:,.2f}", inline=True)
        embed.add_field(name="Exit", value=f"${exit_price:,.2f}", inline=True)
        embed.add_field(name="Amount", value=f"{amount:g}", inline=True)
        embed.add_field(name="Cost Basis", value=f"${cost:,.2f}", inline=True)
        embed.add_field(name="Total Value", value=f"${revenue:,.2f}", inline=True)
        embed.add_field(name="PnL", value=f"**${profit:,.2f}** ({percent:+.2f}%)", inline=False)
        
        await ctx.send(embed=embed)

async def setup(bot):
    # Remove default help command so we can use our own
    bot.remove_command('help')
    await bot.add_cog(General(bot))
