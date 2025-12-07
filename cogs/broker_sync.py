from discord.ext import commands
import discord
import re
from database import db_manager

class Connections(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.group(invoke_without_command=True)
    async def connect(self, ctx):
        """
        Connect external accounts or wallets.
        Usage: .connect crypto <type> <address>
        """
        embed = discord.Embed(
            title="🔗 Connect Accounts",
            description="Securely connect your portfolios to track them automatically.",
            color=discord.Color.blue()
        )
        embed.add_field(
            name="🪙 Crypto Wallets (Auto)",
            value=(
                "Links your public address for secure read-only tracking.\n"
                "` .connect crypto <chain> <address>`\n"
                "Supported: `eth`, `sol`, `btc`"
            ),
            inline=False
        )
        embed.add_field(
            name="📈 Stock Brokers (Manual)",
            value=(
                "For security, we do not ask for broker passwords.\n"
                "Please add your stock positions manually to track real-time value.\n"
                "` .add <ticker> <quantity>`\n"
                "Example: `.add AAPL 10`"
            ),
            inline=False
        )
        embed.set_footer(text="Your privacy is our priority. No passwords stored.")
        await ctx.send(embed=embed)

    @connect.command(name="crypto")
    async def connect_crypto(self, ctx, chain: str, address: str):
        """
        Connect a crypto wallet by public address.
        Usage: .connect crypto eth 0x123...
        """
        chain = chain.lower()
        if chain not in ['eth', 'sol', 'btc']:
            await ctx.send("❌ Unsupported chain. Use `eth`, `sol`, or `btc`.")
            return

        # Basic validation
        valid = False
        if chain == 'eth':
            if re.match(r'^0x[a-fA-F0-9]{40}$', address):
                valid = True
        elif chain == 'sol':
            if len(address) > 30 and len(address) < 45: # loose check for base58
                valid = True
        elif chain == 'btc':
            if len(address) > 26 and len(address) < 35:
                valid = True
        
        if not valid:
            await ctx.send(f"⚠️ That does not look like a valid {chain.upper()} address.")
            return

        await db_manager.add_wallet(ctx.author.id, chain, address)
        
        embed = discord.Embed(title="✅ Wallet Connected", color=discord.Color.green())
        embed.description = f"Successfully linked **{chain.upper()}** wallet.\n`{address}`"
        embed.set_footer(text="This address will be used to track your portfolio.")
        
        # Security: Send as ephemeral if slash, but text commands are public.
        # User requested "so they wont have to give us details" (passwords).
        # Public address is public, so it's fine.
        await ctx.send(embed=embed)

    @connect.command(name="broker", aliases=["stock", "stocks"])
    async def connect_broker(self, ctx):
        """
        Guide for tracking stock portfolios.
        """
        embed = discord.Embed(title="📈 Stock Portfolio Tracking", color=discord.Color.blue())
        embed.description = (
            "**How to track your Stocks:**\n\n"
            "To keep your account secure, we do not ask for brokerage passwords. "
            "Instead, you can track your positions manually with real-time price updates.\n\n"
            "**1. Add a Position:**\n"
            "` .add <SYMBOL> <QUANTITY>`\n"
            "Example: `.add TSLA 15` or `.add NVDA 5.5`\n\n"
            "**2. View Portfolio:**\n"
            "` .portfolio` (Calculates total value live)\n\n"
            "**3. Remove a Position:**\n"
            "` .remove <SYMBOL> <QUANTITY>`"
        )
        embed.set_footer(text="Prices are fetched real-time from global markets.")
        await ctx.send(embed=embed)

    @commands.command()
    async def wallets(self, ctx):
        """List your connected wallets."""
        wallets = await db_manager.get_wallets(ctx.author.id)
        
        if not wallets:
            await ctx.send("You have no connected wallets. Use `.connect` to add one.")
            return
            
        embed = discord.Embed(title="👛 Your Wallets", color=discord.Color.purple())
        for w in wallets:
            # Mask address for privacy in chat
            addr = w['address']
            masked = f"{addr[:6]}...{addr[-4:]}"
            embed.add_field(name=w['wallet_type'].upper(), value=f"`{masked}`", inline=False)
            
        await ctx.send(embed=embed)

    @commands.command()
    async def disconnect(self, ctx, type_or_addr: str):
        """
        Disconnect a wallet.
        Usage: .disconnect eth
        """
        type_or_addr = type_or_addr.lower()
        if type_or_addr in ['eth', 'sol', 'btc']:
            await db_manager.remove_wallet(ctx.author.id, type_or_addr)
            await ctx.send(f"✅ Disconnected your {type_or_addr.upper()} wallet.")
        else:
            await ctx.send("Please specify the wallet type to disconnect (e.g. `eth`).")

async def setup(bot):
    await bot.add_cog(Connections(bot))
