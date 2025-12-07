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
        """Displays help information."""
        embed = discord.Embed(title="Trading Bot Help", color=discord.Color.blue())
        
        embed.add_field(name="General", value="`!ping`, `!help`", inline=False)
        embed.add_field(name="Stocks", value="`!price <symbol>`", inline=False)
        embed.add_field(name="Portfolio", value="`!balance`, `!portfolio`, `!buy <sym> <qty>`, `!sell <sym> <qty>`", inline=False)
        
        await ctx.send(embed=embed)

async def setup(bot):
    # Remove default help command so we can use our own
    bot.remove_command('help')
    await bot.add_cog(General(bot))
