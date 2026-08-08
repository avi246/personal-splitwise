from database.db import get_connection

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

    def create_group(self, group_name):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO Groups (name)
            VALUES (?)
            """, (group_name,))

        conn.commit()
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