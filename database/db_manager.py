import aiosqlite
import os

DB_NAME = "financial_bot.db"

async def init_db():
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                balance REAL DEFAULT 10000.0
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS portfolio (
                user_id INTEGER,
                symbol TEXT,
                quantity INTEGER,
                avg_price REAL,
                PRIMARY KEY (user_id, symbol)
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                symbol TEXT,
                transaction_type TEXT,
                quantity INTEGER,
                price REAL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.commit()

async def get_user_balance(user_id):
    async with aiosqlite.connect(DB_NAME) as db:
        async with db.execute("SELECT balance FROM users WHERE user_id = ?", (user_id,)) as cursor:
            row = await cursor.fetchone()
            if row:
                return row[0]
            else:
                # Initialize user if not exists
                await db.execute("INSERT INTO users (user_id) VALUES (?)", (user_id,))
                await db.commit()
                return 10000.0

async def update_user_balance(user_id, amount):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (amount, user_id))
        await db.commit()

async def get_portfolio(user_id):
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT symbol, quantity, avg_price FROM portfolio WHERE user_id = ? AND quantity > 0", (user_id,)) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]

async def update_portfolio(user_id, symbol, quantity, price, transaction_type):
    symbol = symbol.upper()
    async with aiosqlite.connect(DB_NAME) as db:
        # Record transaction
        await db.execute("""
            INSERT INTO transactions (user_id, symbol, transaction_type, quantity, price)
            VALUES (?, ?, ?, ?, ?)
        """, (user_id, symbol, transaction_type, quantity, price))

        # Update portfolio
        cursor = await db.execute("SELECT quantity, avg_price FROM portfolio WHERE user_id = ? AND symbol = ?", (user_id, symbol))
        row = await cursor.fetchone()
        
        if row:
            current_qty, current_avg = row
            if transaction_type == 'buy':
                new_qty = current_qty + quantity
                new_avg = ((current_qty * current_avg) + (quantity * price)) / new_qty
                await db.execute("UPDATE portfolio SET quantity = ?, avg_price = ? WHERE user_id = ? AND symbol = ?", 
                               (new_qty, new_avg, user_id, symbol))
            elif transaction_type == 'sell':
                new_qty = current_qty - quantity
                if new_qty < 0:
                    raise ValueError("Insufficient quantity")
                if new_qty == 0:
                    await db.execute("DELETE FROM portfolio WHERE user_id = ? AND symbol = ?", (user_id, symbol))
                else:
                    await db.execute("UPDATE portfolio SET quantity = ? WHERE user_id = ? AND symbol = ?", 
                                   (new_qty, user_id, symbol))
        else:
            if transaction_type == 'sell':
                raise ValueError("You do not own this stock")
            await db.execute("INSERT INTO portfolio (user_id, symbol, quantity, avg_price) VALUES (?, ?, ?, ?)", 
                           (user_id, symbol, quantity, price))
        
        await db.commit()
