from database.db import get_connection
from exceptions.user_exceptions import UserAlreadyExistsError
from models.user import User
import sqlite3

class UserRepository:

    def create_user(self,name, email, password_hash):
        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT INTO Users (name, email, password_hash)
                VALUES (?, ?, ?)
                """, (name, email, password_hash))

            conn.commit()
            user_id = cursor.lastrowid
            return User(id=user_id, name=name, email=email, password_hash=password_hash)
        except sqlite3.IntegrityError as error:
            if "Users.email" in str(error):
                raise UserAlreadyExistsError("A user with this email already exists")
            raise
        finally:
            conn.close()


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