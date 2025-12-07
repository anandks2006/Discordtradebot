import aiosqlite
import os

DB_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "database")
DB_FILE = os.path.join(DB_DIR, "financial_bot.db")

async def init_db():
    if not os.path.exists(DB_DIR):
        os.makedirs(DB_DIR)
        
    async with aiosqlite.connect(DB_FILE) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS portfolios (
                user_id INTEGER,
                symbol TEXT,
                quantity REAL,
                PRIMARY KEY (user_id, symbol)
            )
        """)
        await db.commit()

async def add_position(user_id, symbol, quantity):
    async with aiosqlite.connect(DB_FILE) as db:
        # Check if position exists
        async with db.execute("SELECT quantity FROM portfolios WHERE user_id = ? AND symbol = ?", (user_id, symbol)) as cursor:
            row = await cursor.fetchone()
            
        if row:
            new_qty = row[0] + quantity
            if new_qty <= 0:
                await db.execute("DELETE FROM portfolios WHERE user_id = ? AND symbol = ?", (user_id, symbol))
            else:
                await db.execute("UPDATE portfolios SET quantity = ? WHERE user_id = ? AND symbol = ?", (new_qty, user_id, symbol))
        else:
            if quantity > 0:
                await db.execute("INSERT INTO portfolios (user_id, symbol, quantity) VALUES (?, ?, ?)", (user_id, symbol, quantity))
        
        await db.commit()

async def set_position(user_id, symbol, quantity):
    async with aiosqlite.connect(DB_FILE) as db:
        if quantity <= 0:
            await db.execute("DELETE FROM portfolios WHERE user_id = ? AND symbol = ?", (user_id, symbol))
        else:
            # Check if exists to update or insert
            async with db.execute("SELECT quantity FROM portfolios WHERE user_id = ? AND symbol = ?", (user_id, symbol)) as cursor:
                row = await cursor.fetchone()
            
            if row:
                await db.execute("UPDATE portfolios SET quantity = ? WHERE user_id = ? AND symbol = ?", (quantity, user_id, symbol))
            else:
                await db.execute("INSERT INTO portfolios (user_id, symbol, quantity) VALUES (?, ?, ?)", (user_id, symbol, quantity))
        
        await db.commit()

async def remove_position(user_id, symbol, quantity):
    # Reuse add_position logic with negative quantity
    await add_position(user_id, symbol, -quantity)

async def get_portfolio(user_id):
    async with aiosqlite.connect(DB_FILE) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT symbol, quantity FROM portfolios WHERE user_id = ?", (user_id,)) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]

async def delete_portfolio(user_id):
    async with aiosqlite.connect(DB_FILE) as db:
        await db.execute("DELETE FROM portfolios WHERE user_id = ?", (user_id,))
        await db.commit()
