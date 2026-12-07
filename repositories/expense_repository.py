from database.db import get_connection


class ExpenseRepository:

    def create_expense(
        self,
        group_id,
        created_by,
        title,
        amount_cents,
        split_type,
        payers,
        split_details,
        obligations
    ):
        conn = get_connection()

        try:
            cursor = conn.cursor()

            cursor.execute(
                """
                INSERT INTO Expenses
                    (title, amount_cents, created_by, group_id, split_type)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    title,
                    amount_cents,
                    created_by,
                    group_id,
                    split_type
                )
            )

            expense_id = cursor.lastrowid

            cursor.executemany(
                """
                INSERT INTO ExpensePayers
                    (expense_id, user_id, amount_cents)
                VALUES (?, ?, ?)
                """,
                [
                    (expense_id, payer["user_id"],
                     payer["amount_cents"])
                    for payer in payers
                ]
            )

            cursor.executemany(
                """
                INSERT INTO ExpenseSplitDetails
                    (expense_id, user_id, split_value)
                VALUES (?, ?, ?)
                """,
                [
                    (expense_id, detail["user_id"],
                     detail["split_value"])
                    for detail in split_details
                ]
            )

            cursor.executemany(
                """
                INSERT INTO ExpenseObligations
                    (expense_id, debtor_id, creditor_id,
                     amount_at_settlement)
                VALUES (?, ?, ?, NULL)
                """,
                [
                    (
                        expense_id,
                        obligation["debtor_id"],
                        obligation["creditor_id"],
                    )
                    for obligation in obligations
                ]
            )

            conn.commit()
            return expense_id

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()
