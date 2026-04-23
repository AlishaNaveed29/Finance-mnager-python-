from db_connection import get_connection
from datetime import date

class DatabaseHandler:                     
    def __init__(self):
        self.conn = get_connection()
        self.create_tables()

    def create_tables(self):
        cur = self.conn.cursor()

        # TRANSACTIONS TABLE
        cur.execute("""
        IF OBJECT_ID('transactions', 'U') IS NULL
        BEGIN
            CREATE TABLE transactions (
                id INT IDENTITY(1,1) PRIMARY KEY,
                amount DECIMAL(10,2) NOT NULL,
                category VARCHAR(50) NOT NULL,
                type VARCHAR(10) CHECK (type IN ('Income','Expense')) NOT NULL,
                date DATE NOT NULL
            )
        END
        """)

        # BUDGETS TABLE
        cur.execute("""
        IF OBJECT_ID('budgets', 'U') IS NULL
        BEGIN
            CREATE TABLE budgets (
                category VARCHAR(50) PRIMARY KEY,
                monthly_limit DECIMAL(10,2) NOT NULL
            )
        END
        """)

        self.conn.commit()

    # ---------------- TRANSACTIONS ----------------
    def add_transaction(self, amount, category, ttype, tx_date):
        cur = self.conn.cursor()
        cur.execute(
            """
            INSERT INTO transactions (amount, category, type, date)
            VALUES (?, ?, ?, ?)
            """,
            (amount, category, ttype, tx_date)
        )
        self.conn.commit()

    def get_transactions(self, month=None):
        cur = self.conn.cursor()
        if month:
            cur.execute("""
                SELECT id, amount, category, type, date
                FROM transactions
                WHERE MONTH(date)=? AND YEAR(date)=YEAR(GETDATE())
                ORDER BY date DESC
            """, (month,))
        else:
            cur.execute("""
                SELECT id, amount, category, type, date
                FROM transactions
                ORDER BY date DESC
            """)
        return cur.fetchall()

    def delete_transaction(self, tid):
        cur = self.conn.cursor()
        cur.execute("DELETE FROM transactions WHERE id=?", (tid,))
        self.conn.commit()

    def update_transaction(self, tid, amount, category, ttype):
        cur = self.conn.cursor()
        cur.execute("""
            UPDATE transactions
            SET amount=?, category=?, type=?
            WHERE id=?
        """, (amount, category, ttype, tid))
        self.conn.commit()

    # ---------------- BUDGETS ----------------
    def set_budget(self, category, limit_amount):
        cur = self.conn.cursor()
        cur.execute("""
        MERGE budgets AS target
        USING (SELECT ? AS category, ? AS monthly_limit) AS source
        ON target.category = source.category
        WHEN MATCHED THEN
            UPDATE SET monthly_limit = source.monthly_limit
        WHEN NOT MATCHED THEN
            INSERT (category, monthly_limit)
            VALUES (source.category, source.monthly_limit);
        """, (category, limit_amount))
        self.conn.commit()
    def delete_budget(self, category):
        cur = self.conn.cursor()
        cur.execute(
            "DELETE FROM budgets WHERE category = ?",
            (category,)
        )
        self.conn.commit()


    def get_all_budgets(self):
        cur = self.conn.cursor()
        cur.execute("SELECT category, monthly_limit FROM budgets")
        return cur.fetchall()

    # ---------------- CATEGORIES ----------------
    def get_categories(self):
        base = [
            "Food", "Rent", "Transport", "Shopping", "Entertainment",
            "Health", "Education", "Bills", "Travel", "Salary", "Other"
        ]
        cur = self.conn.cursor()
        cur.execute("SELECT DISTINCT category FROM transactions")
        db_cats = [r[0] for r in cur.fetchall() if r[0]]
        return sorted(set(base + db_cats))
