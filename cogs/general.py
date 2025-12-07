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

    @commands.command()
    async def help(self, ctx):
        """Show the help menu."""
        embed = discord.Embed(
            title="💎 Crypto Trade Terminal",
            description="Advanced real-time portfolio tracking and market analysis.",
            color=discord.Color.from_rgb(0, 168, 255) # Premium Blue
        )
        
        embed.set_thumbnail(url=self.bot.user.avatar.url if self.bot.user.avatar else None)
        embed.set_image(url="https://i.imgur.com/8Q9Z5lH.png") # Placeholder banner
        
        # 🛡️ Portfolio & Security
        embed.add_field(
            name="🛡️ Portfolio & Security",
            value=(
                "**`.portfolio`** - View your total net worth (Stocks + Crypto)\n"
                "**`.add <sym> <qty>`** - Manually add positions (e.g. `.add AAPL 10`)\n"
                "**`.remove <sym> <qty>`** - Remove positions\n"
                "**`.connect`** - Securely link Crypto Wallets or learn Stock tracking\n"
                "**`.privacy`** - Toggle visibility of your Stocks/Crypto (Public/Private)\n"
                "**`.clearpf`** - Reset your entire tracker"
            ),
            inline=False
        )

        # 📊 Market Intelligence
        embed.add_field(
            name="📊 Market Intelligence",
            value=(
                "**`.price <sym>`** - Live price & market state (e.g. `.price BTC`)\n"
                "**`.chart <sym> [period]`** - View professional candle charts\n"
                "**`.news <sym>`** - Latest headlines for any asset"
            ),
            inline=False
        )

        # 🚨 Tools & utilities
        embed.add_field(
            name="🚨 Pro Tools",
            value=(
                "**`.alert <sym> > <price>`** - Set DM price alerts (e.g. `.alert SOL > 150`)\n"
                "**`.alerts`** - Manage active price monitors\n"
                "**`.calc <entry> <exit> <amt>`** - Calculate PnL instantly\n"
                "**`.gas`** - Check Ethereum gas fees"
            ),
            inline=False
        )

        embed.set_footer(text="Trade Terminal • v2.0 • Data provided by Yahoo Finance & On-Chain")
        
        await ctx.send(embed=embed)

    @commands.command()
    async def gas(self, ctx):
        """Check current crypto gas fees."""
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
