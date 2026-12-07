from repositories.group_repository import GroupRepository

class GroupService:
    def __init__(self, group_repository):
        self.group_repository = group_repository

    def get_all_groups(self):
        return self.group_repository.get_all_groups()

    def get_groups_for_user(self, user_id):
        return self.group_repository.get_groups_for_user(user_id)

    def create_group(self, group_name, user_id):
        self.group_repository.create_group(group_name, user_id)

    def get_group_by_id(self, group_id):
        return self.group_repository.get_group_by_id(group_id)

    def add_member(self, group_id, user_id):
        self.group_repository.add_member(group_id, user_id)

    def get_group_members(self, group_id):
        return self.group_repository.get_group_members(group_id)