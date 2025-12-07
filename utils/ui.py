import discord
import io
from utils import chart_gen
from utils import data_fetcher

class TimeSelect(discord.ui.Select):
    def __init__(self, symbol, current_type, is_portfolio=False):
        self.symbol = symbol
        self.current_type = current_type
        self.is_portfolio = is_portfolio
        
        options = [
            discord.SelectOption(label="1 Day", value="1d"),
            discord.SelectOption(label="5 Days", value="5d"),
            discord.SelectOption(label="1 Month", value="1mo"),
            discord.SelectOption(label="3 Months", value="3mo"),
            discord.SelectOption(label="6 Months", value="6mo"),
            discord.SelectOption(label="1 Year", value="1y"),
            discord.SelectOption(label="Year to Date", value="ytd"),
            discord.SelectOption(label="Max", value="max"),
        ]
        super().__init__(placeholder="Select Timeframe", min_values=1, max_values=1, options=options, row=0)

    async def callback(self, interaction: discord.Interaction):
        await interaction.response.defer()
        period = self.values[0]
        
        # Determine interval based on period for best visuals
        interval_map = {
            "1d": "5m", "5d": "15m", "1mo": "60m", 
            "3mo": "1d", "6mo": "1d", "1y": "1d", 
            "ytd": "1d", "max": "1wk"
        }
        interval = interval_map.get(period, "1d")

        view = self.view
        
        if self.is_portfolio:
             # Logic for portfolio chart update
             pass 
        else:
             # Logic for single asset chart update
             image_buf = await chart_gen.generate_chart(self.symbol, period, interval, self.current_type)
             
             if not image_buf:
                 await interaction.followup.send("❌ Could not generate chart.", ephemeral=True)
                 return

             file = discord.File(image_buf, filename="chart.png")
             embed = interaction.message.embeds[0]
             embed.set_image(url="attachment://chart.png")
             embed.set_footer(text=f"Period: {period} | Interval: {interval}")
             
             # Re-instantiate view to update state if needed, or just keep current
             view.period = period
             view.interval = interval
             
             await interaction.message.edit(embed=embed, file=file, view=view)


class ChartTypeButton(discord.ui.Button):
    def __init__(self, label, style, chart_type, view_ref):
        super().__init__(label=label, style=style, row=1)
        self.chart_type = chart_type
        self.view_ref = view_ref

    async def callback(self, interaction: discord.Interaction):
        await interaction.response.defer()
        self.view_ref.chart_type = self.chart_type
        
        # Regenerate chart
        image_buf = await chart_gen.generate_chart(
            self.view_ref.symbol, 
            self.view_ref.period, 
            self.view_ref.interval, 
            self.chart_type
        )
        
        file = discord.File(image_buf, filename="chart.png")
        embed = interaction.message.embeds[0]
        embed.set_image(url="attachment://chart.png")
        
        await interaction.message.edit(embed=embed, file=file, view=self.view_ref)


class ChartView(discord.ui.View):
    def __init__(self, symbol, period="1mo", interval="1d", chart_type="candle", user_id=None):
        super().__init__(timeout=180)
        self.symbol = symbol
        self.period = period
        self.interval = interval
        self.chart_type = chart_type
        self.user_id = user_id # Owner ID
        
        # Add Select for Timeframe
        self.add_item(TimeSelect(symbol, chart_type))
        
        # Add Buttons for Type
        self.add_item(ChartTypeButton("📈 Line", discord.ButtonStyle.secondary, "line", self))
        self.add_item(ChartTypeButton("🕯️ Candle", discord.ButtonStyle.secondary, "candle", self))

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if self.user_id:
            if interaction.user.id != self.user_id:
                await interaction.response.send_message("❌ This control is not for you.", ephemeral=True)
                return False
        return True

class PortfolioView(discord.ui.View):
    def __init__(self, user_id, portfolio_data):
        super().__init__(timeout=180)
        self.user_id = user_id # Owner ID
        self.portfolio_data = portfolio_data # List of dicts {symbol, quantity, ...}

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if self.user_id:
            if interaction.user.id != self.user_id:
                await interaction.response.send_message("❌ This portfolio view is private.", ephemeral=True)
                return False
        return True

    @discord.ui.button(label="📊 View Performance Chart", style=discord.ButtonStyle.blurple, row=0)
    async def performance_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer()
        
        # Calculate historical value of current holdings
        msg = await interaction.followup.send("🔄 Generating portfolio performance chart...", ephemeral=True)
        
        image_buf = await chart_gen.generate_portfolio_chart(self.portfolio_data, "1y", "1d")
        
        if image_buf:
            file = discord.File(image_buf, filename="portfolio_chart.png")
            embed = discord.Embed(title="📈 Portfolio Performance (Last 1 Year)", color=discord.Color.blurple())
            embed.set_image(url="attachment://portfolio_chart.png")
            embed.set_footer(text="Shows local value of CURRENT holdings over time.")
            await msg.edit(content="", embed=embed, attachments=[file])
        else:
            await msg.edit(content="❌ Could not generate detailed history.")

    @discord.ui.select(placeholder="Select Asset to View Chart", row=1)
    async def select_asset(self, interaction: discord.Interaction, select: discord.ui.Select):
        # Allow selecting an asset from the portfolio to view its individual chart
        symbol = select.values[0]
        await interaction.response.send_message(f"Generating chart for **{symbol}**...", ephemeral=True)
        
        # Trigger the chart generation independently
        # We can simulate the chart command flow
        image_buf = await chart_gen.generate_chart(symbol, "1mo", "1d", "candle")
        file = discord.File(image_buf, filename="chart.png")
        
        embed = discord.Embed(title=f"📉 Chart: {symbol}", color=discord.Color.dark_blue())
        embed.set_image(url="attachment://chart.png")
        embed.set_footer(text="Period: 1mo | Interval: 1d")
        
        # Propagate user_id to the new view so it remains private
        view = ChartView(symbol, "1mo", "1d", "candle", user_id=self.user_id)
        await interaction.followup.send(embed=embed, file=file, view=view)

    # Dynamic initialization of select options based on portfolio
    def add_tickers(self):
        options = []
        for item in self.portfolio_data[:25]: # Limit to 25 for Discord Select
            options.append(discord.SelectOption(label=item['symbol'], description=f"Qty: {item['quantity']}"))
        
        if options:
            self.select_asset.options = options
        else:
            self.remove_item(self.select_asset)

