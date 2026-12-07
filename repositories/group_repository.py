from database.db import get_connection
import sqlite3
from exceptions.group_exceptions import AlreadyMemberError

class GroupRepository:
    def get_all_groups(self):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, name, created_by
            FROM Groups
            """)

        groups = cursor.fetchall()
        conn.close()

        return groups

    def create_group(self, group_name, user_id):
        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT INTO Groups (name, created_by)
                VALUES (?, ?)
                """, (group_name, user_id))

            group_id = cursor.lastrowid

            cursor.execute("""
                INSERT INTO GroupUsers (group_id, user_id)
                VALUES (?, ?)
                """, (group_id, user_id))

            conn.commit()
        except:
            conn.rollback()
            raise
        finally:
            conn.close()


    def get_group_by_id(self, group_id):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, name, created_by
            FROM Groups
            WHERE id = ?
            """, (group_id,))

        group = cursor.fetchone()
        conn.close()

        return group

    def get_groups_for_user(self, user_id):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT Groups.id, Groups.name, Groups.created_by
            FROM Groups
            JOIN GroupUsers ON Groups.id = GroupUsers.group_id
            WHERE GroupUsers.user_id = ?
            """, (user_id,))

        groups = cursor.fetchall()
        conn.close()
        return groups

    def add_member(self, group_id, user_id):
        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT INTO GroupUsers (group_id, user_id)
                VALUES (?, ?)
                """, (group_id, user_id))

            conn.commit()

        except sqlite3.IntegrityError:
            conn.rollback()
            raise AlreadyMemberError(
                "User is already a member of this group"
            )

        finally:
            conn.close()

    def get_group_members(self, group_id):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT Users.id, Users.name, Users.email
            FROM Users
            JOIN GroupUsers ON Users.id = GroupUsers.user_id
            WHERE GroupUsers.group_id = ?
            """, (group_id,))

        members = cursor.fetchall()
        conn.close()
        return members