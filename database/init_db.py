import sqlite3


conn = sqlite3.connect("splitwise.db")
cursor = conn.cursor()


cursor.execute("""
    CREATE TABLE IF NOT EXISTS Groups (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        created_by INTEGER
    )
""")


cursor.execute("""
    CREATE TABLE IF NOT EXISTS Users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        password_hash TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
""")

cursor.execute("""
    CREATE TABLE IF NOT EXISTS GroupUsers (
        group_id INTEGER NOT NULL,
        user_id INTEGER NOT NULL,

        PRIMARY KEY (group_id, user_id),
        
        FOREIGN KEY (group_id) REFERENCES Groups(id) ON DELETE CASCADE,
        FOREIGN KEY (user_id) REFERENCES Users(id) ON DELETE CASCADE
    )
""")

cursor.execute("""
    CREATE TABLE IF NOT EXISTS Expenses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        amount REAL NOT NULL,
        created_by INTEGER NOT NULL,
        group_id INTEGER,

        split_type TEXT NOT NULL CHECK (
            split_type IN ('EQUAL', 'EXACT', 'PERCENTAGE', 'SHARES')
        ),

        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

        FOREIGN KEY (created_by) REFERENCES Users(id) ON DELETE CASCADE,
        FOREIGN KEY (group_id) REFERENCES Groups(id) ON DELETE CASCADE
        )
        """)

cursor.execute("""
    CREATE TABLE IF NOT EXISTS ExpensePayers (
        expense_id INTEGER NOT NULL,
        user_id INTEGER NOT NULL,
        amount REAL NOT NULL,

        PRIMARY KEY (expense_id, user_id),

        FOREIGN KEY (expense_id) REFERENCES Expenses(id) ON DELETE CASCADE,
        FOREIGN KEY (user_id) REFERENCES Users(id) ON DELETE CASCADE
    )
""")

cursor.execute("""
    CREATE TABLE IF NOT EXISTS ExpenseSplitDetails (
        expense_id INTEGER NOT NULL,
        user_id INTEGER NOT NULL,
        split_value REAL NOT NULL,
        
        PRIMARY KEY (expense_id, user_id),
        
        FOREIGN KEY (expense_id) REFERENCES Expenses(id) ON DELETE CASCADE,
        FOREIGN KEY (user_id) REFERENCES Users(id) ON DELETE CASCADE
    )
""")

cursor.execute("""
    CREATE TABLE IF NOT EXISTS ExpenseObligations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        expense_id INTEGER NOT NULL,
        debtor_id INTEGER NOT NULL,
        creditor_id INTEGER NOT NULL,
        amount_at_settlement REAL,

        CHECK (debtor_id != creditor_id),

        FOREIGN KEY (expense_id) REFERENCES Expenses(id) ON DELETE CASCADE,
        FOREIGN KEY (debtor_id) REFERENCES Users(id) ON DELETE CASCADE,
        FOREIGN KEY (creditor_id) REFERENCES Users(id) ON DELETE CASCADE
        )
    """)

conn.commit()
conn.close()