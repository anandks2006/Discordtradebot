from discord.ext import commands
import discord
from database import db_manager
from utils import data_fetcher

class Portfolio(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command()
    async def add(self, ctx, symbol: str, quantity: float):
        """Add a stock/crypto to your portfolio tracker. Usage: .add BTC 0.5"""
        if quantity <= 0:
            await ctx.send("❌ Quantity must be positive.")
            return

        msg = await ctx.send(f"🔍 Validating **{symbol}**...")

        # standardizing symbol
        data = await data_fetcher.get_ticker_details(symbol)
        if not data:
            await msg.edit(content=f"❌ Could not find data for **{symbol}**.")
            return

        # Use the "official" symbol from the data fetcher (e.g. BTC-USD instead of btc)
        official_symbol = data['symbol']
        
        await db_manager.add_position(ctx.author.id, official_symbol, quantity)
        
        embed = discord.Embed(title="✅ Position Added", color=discord.Color.green())
        embed.description = f"Added **{quantity}** of **{official_symbol}** to your portfolio."
        embed.set_footer(text=f"Current Price: ${data['price']:,.2f}")
        
        await msg.edit(content="", embed=embed)

    @commands.command()
    async def remove(self, ctx, symbol: str, quantity: float):
        """Remove a stock/crypto from your portfolio tracker. Usage: .remove BTC 0.2"""
        if quantity <= 0:
            await ctx.send("❌ Quantity must be positive.")
            return
            
        # We try to guess the symbol formatting if simple usage, but usually it's best to match DB.
        # Let's just try to upper() it first. 
        # A more robust way would be to check the DB for fuzzy matches, but simple is good for now.
        
        # We do need to handle the case where user stored 'BTC' but inadvertently meant 'BTC-USD' if we forced that earlier.
        # But my add command forces the official symbol. So the user might type 'btc' and we need to resolve it to 'BTC-USD' again to match the DB key.
        
        msg = await ctx.send(f"Processing removal for **{symbol}**...")
        
        # Resolve symbol to ensure we match what's in the DB
        data = await data_fetcher.get_ticker_details(symbol)
        if data:
            official_symbol = data['symbol']
        else:
            # If we can't look it up, maybe they added a custom one or the API is down? 
            # Fallback to simple uppercase
            official_symbol = symbol.upper()
            
        await db_manager.remove_position(ctx.author.id, official_symbol, quantity)
        
        embed = discord.Embed(title="✅ Position Removed", color=discord.Color.orange())
        embed.description = f"Removed **{quantity}** of **{official_symbol}** from your portfolio."
        
        await msg.edit(content="", embed=embed)

    @commands.command()
    async def privacy(self, ctx, category: str = None, status: str = None):
        """
        Configure privacy settings for your portfolio.
        Usage: .privacy [category] [status]
        Categories: stocks, crypto
        Status: public, private
        Example: .privacy stocks private
        """
        if not category or not status:
             settings = await db_manager.get_privacy_settings(ctx.author.id)
             embed = discord.Embed(title="🔒 Privacy Settings", color=discord.Color.blue())
             embed.description = (
                 f"**Stocks Public:** {'✅' if settings['stocks_public'] else '❌'}\n"
                 f"**Crypto Public:** {'✅' if settings['crypto_public'] else '❌'}\n\n"
                 "To change settings:\n"
                 "`.privacy stocks public`\n"
                 "`.privacy crypto private`"
             )
             await ctx.send(embed=embed)
             return
        
        category = category.lower()
        status = status.lower()
        is_public = (status == "public")
        
        if category in ["stock", "stocks"]:
            await db_manager.update_privacy_settings(ctx.author.id, stocks_public=is_public)
            await ctx.send(f"✅ **Stocks** are now **{'Public' if is_public else 'Private'}**.")
        elif category in ["crypto", "cryptos"]:
            await db_manager.update_privacy_settings(ctx.author.id, crypto_public=is_public)
            await ctx.send(f"✅ **Crypto** is now **{'Public' if is_public else 'Private'}**.")
        else:
            await ctx.send("❌ Invalid category. Use `stocks` or `crypto`.")

    @commands.command(aliases=['pf'])
    async def portfolio(self, ctx):
        """View your portfolio value based on real-time data."""
        pf = await db_manager.get_portfolio(ctx.author.id)
        wallets = await db_manager.get_wallets(ctx.author.id)
        
        if not pf and not wallets:
            embed = discord.Embed(
                title="📂 Portfolio Empty",
                description="You aren't tracking any assets. Use `.add <symbol> <qty>` or `.connect` to start tracking!",
                color=discord.Color.light_grey()
            )
            await ctx.send(embed=embed)
            return

        # Check Privacy
        settings = await db_manager.get_privacy_settings(ctx.author.id)
        is_dm = isinstance(ctx.channel, discord.DMChannel)
        
        # Determine strictness
        # If not in DM, check flags.
        show_stocks = True
        show_crypto = True 
        
        if not is_dm:
            if not settings['stocks_public']:
                show_stocks = False
            if not settings['crypto_public']:
                show_crypto = False
                
        # If everything is hidden, send to DM
        if not is_dm and not show_stocks and not show_crypto:
            try:
                await ctx.author.send("🔄 Fetching your portfolio...")
                # Recursively call or duplicate logic for DM ctx?
                # Easier: Just force DM context virtually or handle display here.
                # Let's handle display here, but target `ctx.author` for sending.
                target_dest = ctx.author
                await ctx.send(f"🔒 Sent your portfolio to DMs. Use `.privacy` to change settings.", delete_after=10)
                # We need to treat flags as True since we are sending to DM
                show_stocks = True
                show_crypto = True
            except discord.Forbidden:
                await ctx.send("❌ I cannot DM you. Please enable DMs or make your portfolio public.")
                return
        else:
            target_dest = ctx.channel
            if not is_dm:
                await ctx.send("🔄 Fetching real-time data...", delete_after=5)

        # Prepare Data
        # Extract symbols
        symbols = [item['symbol'] for item in pf]
        realtime_data = await data_fetcher.get_prices_batch(symbols)
        
        total_value = 0
        description_lines = []
        
        # Build Portfolio List (Stocks/Assets manually added)
        if show_stocks:
             for item in pf:
                sym = item['symbol']
                qty = item['quantity']
                data = realtime_data.get(sym)
                
                # Check if it's crypto (simple heuristic or separation needed?)
                # user requested separation. 
                # Currently DB mixes them. We can heuristic check "-USD" or just use the settings generally.
                # Ideally we separate by type in DB, but for now let's assume 'pf' items are "Stocks" mostly or user managed.
                # The user said "keep their crypto public but stocks public" (sic).
                # Implementation: The DB `portfolios` table contains Manual entries. `user_wallets` contains connected wallets.
                # Let's treat Manual Entries as "Stocks/Manual" (controlled by stocks_public)
                # and Wallets as "Crypto/Wallets" (controlled by crypto_public).
                # Exception: Manual crypto entries (like BTC manually added).
                # We will stick to: Manual Entries -> 'Stocks' Setting (or General), Wallets -> 'Crypto' Setting.
                
                if data:
                    price = data['price']
                    value = price * qty
                    total_value += value
                    
                    change_emoji = "📈" if data['change'] >= 0 else "📉"
                    price_str = f"${price:,.2f}" if price >= 0.01 else f"${price:.6f}"
                    value_str = f"${value:,.2f}"
                    
                    line = (
                        f"**{sym}** (x{qty:g})\n"
                        f"Price: `{price_str}` • Value: `{value_str}` {change_emoji}"
                    )
                    description_lines.append(line)
                else:
                    description_lines.append(f"**{sym}** (x{qty:g})\n⚠️ Could not fetch price.")
        elif pf:
             description_lines.append(f"**{len(pf)} Positions Hidden** (Private)")

        # Build Wallet List
        wallet_lines = []
        if show_crypto:
             if wallets:
                for w in wallets:
                    addr = w['address']
                    masked = f"{addr[:6]}...{addr[-4:]}"
                    wallet_lines.append(f"**{w['wallet_type'].upper()}**: `{masked}`")
        elif wallets:
             wallet_lines.append("**Wallets Hidden** (Private)")
             
        # Create Embed
        embed = discord.Embed(title=f"📈 {ctx.author.display_name}'s Portfolio", color=discord.Color.blurple())
        embed.set_thumbnail(url=ctx.author.avatar.url if ctx.author.avatar else None)
        
        full_desc = "\n\n".join(description_lines)
        if len(full_desc) > 2000:
             full_desc = full_desc[:1997] + "..."
        if not full_desc:
            full_desc = "No manual positions."
            
        embed.description = full_desc
        
        if wallet_lines:
             embed.add_field(name="🔗 Wallets", value="\n".join(wallet_lines), inline=False)
             
        embed.add_field(name="💰 Total Value (Manual)", value=f"**${total_value:,.2f}**", inline=False)
        embed.set_footer(text="Values based on real-time market data.")
        embed.timestamp = discord.utils.utcnow()
        
        # Interactive View (Restricted to Owner)
        from utils import ui
        view = ui.PortfolioView(ctx.author.id, pf)
        view.add_tickers()
        
        await target_dest.send(embed=embed, view=view)

    @commands.command()
    async def clearpf(self, ctx):
        """Clear your entire portfolio tracker."""
        await db_manager.delete_portfolio(ctx.author.id)
        await ctx.send("🗑️ Portfolio tracker cleared.")

async def setup(bot):
    await bot.add_cog(Portfolio(bot))
