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
        await db.execute("""
            CREATE TABLE IF NOT EXISTS user_wallets (
                user_id INTEGER,
                wallet_type TEXT,
                address TEXT,
                PRIMARY KEY (user_id, wallet_type)
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS user_privacy (
                user_id INTEGER PRIMARY KEY,
                stocks_public INTEGER DEFAULT 0,
                crypto_public INTEGER DEFAULT 0
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS alerts (
                user_id INTEGER,
                symbol TEXT,
                condition TEXT,
                target_price REAL,
                channel_id INTEGER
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

async def add_wallet(user_id, wallet_type, address):
    async with aiosqlite.connect(DB_FILE) as db:
        # Upsert wallet
        async with db.execute("SELECT address FROM user_wallets WHERE user_id = ? AND wallet_type = ?", (user_id, wallet_type)) as cursor:
            row = await cursor.fetchone()
        
        if row:
            await db.execute("UPDATE user_wallets SET address = ? WHERE user_id = ? AND wallet_type = ?", (address, user_id, wallet_type))
        else:
            await db.execute("INSERT INTO user_wallets (user_id, wallet_type, address) VALUES (?, ?, ?)", (user_id, wallet_type, address))
        await db.commit()

async def get_wallets(user_id):
    async with aiosqlite.connect(DB_FILE) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT wallet_type, address FROM user_wallets WHERE user_id = ?", (user_id,)) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]

async def remove_wallet(user_id, wallet_type):
    async with aiosqlite.connect(DB_FILE) as db:
        await db.execute("DELETE FROM user_wallets WHERE user_id = ? AND wallet_type = ?", (user_id, wallet_type))
        await db.commit()

async def get_privacy_settings(user_id):
    """
    Returns dict: {'stocks_public': bool, 'crypto_public': bool}
    Default: Both False (Private)
    """
    async with aiosqlite.connect(DB_FILE) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT stocks_public, crypto_public FROM user_privacy WHERE user_id = ?", (user_id,)) as cursor:
            row = await cursor.fetchone()
            if row:
                return dict(row)
            else:
                return {'stocks_public': 0, 'crypto_public': 0}

async def update_privacy_settings(user_id, stocks_public=None, crypto_public=None):
    async with aiosqlite.connect(DB_FILE) as db:
        # Check existence
        async with db.execute("SELECT * FROM user_privacy WHERE user_id = ?", (user_id,)) as cursor:
            exists = await cursor.fetchone()
        
        if not exists:
            # Create default first
            await db.execute("INSERT INTO user_privacy (user_id, stocks_public, crypto_public) VALUES (?, 0, 0)", (user_id,))
            
        params = []
        sql_parts = []
        if stocks_public is not None:
            sql_parts.append("stocks_public = ?")
            params.append(int(stocks_public))
        if crypto_public is not None:
            sql_parts.append("crypto_public = ?")
            params.append(int(crypto_public))
            
        if sql_parts:
            params.append(user_id)
            sql = f"UPDATE user_privacy SET {', '.join(sql_parts)} WHERE user_id = ?"
            await db.execute(sql, tuple(params))
            
        await db.commit()

async def add_alert(user_id, symbol, condition, price, channel_id):
    # condition: 'above' or 'below'
    async with aiosqlite.connect(DB_FILE) as db:
        await db.execute("""
            INSERT INTO alerts (user_id, symbol, condition, target_price, channel_id) 
            VALUES (?, ?, ?, ?, ?)
        """, (user_id, symbol, condition, price, channel_id))
        await db.commit()

async def get_all_alerts():
    async with aiosqlite.connect(DB_FILE) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT rowid, * FROM alerts") as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]

async def delete_alert(rowid):
    async with aiosqlite.connect(DB_FILE) as db:
        await db.execute("DELETE FROM alerts WHERE rowid = ?", (rowid,))
        await db.commit()

async def get_user_alerts(user_id):
    async with aiosqlite.connect(DB_FILE) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT rowid, * FROM alerts WHERE user_id = ?", (user_id,)) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]
