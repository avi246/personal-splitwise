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
        amount_cents INTEGER NOT NULL CHECK (amount_cents > 0),
        created_by INTEGER NOT NULL,
        group_id INTEGER,

        split_type TEXT NOT NULL CHECK (
            split_type IN ('equal', 'exact', 'percentage', 'shares')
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
        amount_cents INTEGER NOT NULL CHECK (amount_cents > 0),

        PRIMARY KEY (expense_id, user_id),

        FOREIGN KEY (expense_id) REFERENCES Expenses(id) ON DELETE CASCADE,
        FOREIGN KEY (user_id) REFERENCES Users(id) ON DELETE CASCADE
    )
""")

cursor.execute("""
    CREATE TABLE IF NOT EXISTS ExpenseSplitDetails (
        expense_id INTEGER NOT NULL,
        user_id INTEGER NOT NULL,
        -- Meaning depends on Expenses.split_type:
        --   equal, exact : cents this person owes
        --   percentage   : hundredths of a percent (33.33% is stored as 3333)
        --   shares       : number of shares
        split_value INTEGER NOT NULL CHECK (split_value > 0),
        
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
        -- NULL = not settled yet. Otherwise the amount, in cents, that was paid.
        amount_at_settlement INTEGER,

        CHECK (debtor_id != creditor_id),

        FOREIGN KEY (expense_id) REFERENCES Expenses(id) ON DELETE CASCADE,
        FOREIGN KEY (debtor_id) REFERENCES Users(id) ON DELETE CASCADE,
        FOREIGN KEY (creditor_id) REFERENCES Users(id) ON DELETE CASCADE
        )
    """)

conn.commit()
conn.close()