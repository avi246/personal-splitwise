from database.db import get_connection
from models.user import User


class UserRepository:

    def create_user(self,name, email, password_hash):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO Users (name, email, password_hash)
            VALUES (?, ?, ?)
            """, (name, email, password_hash))

        conn.commit()
        user_id = cursor.lastrowid
        conn.close()

        return user_id

    def get_user_by_email(self, email):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, name, email, password_hash
            FROM Users
            WHERE email = ?
            """, (email,))

        user = cursor.fetchone()
        conn.close()

        if user is None:
            return None

        return User(id=user["id"], name=user["name"], email=user["email"], password_hash=user["password_hash"])

    def get_user_by_id(self, user_id):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, name, email, password_hash
            FROM Users
            WHERE id = ?
            """, (user_id,))

        user = cursor.fetchone()
        conn.close()

        if user is None:
            return None

        return User(id=user["id"], name=user["name"], email=user["email"], password_hash=user["password_hash"])