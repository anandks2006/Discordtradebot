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
                 "`.sync webull` - Sync with Webull (requires env vars)\n"
                 "`.clearpf` - Reset your portfolio"
             ),
             inline=False
        )
        
        embed.set_footer(text="Crypto Trade Terminal • v1.0")
        
        await ctx.send(embed=embed)

async def setup(bot):
    # Remove default help command so we can use our own
    bot.remove_command('help')
    await bot.add_cog(General(bot))
