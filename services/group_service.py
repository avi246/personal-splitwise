from repositories.group_repository import GroupRepository

class GroupService:
    def __init__(self, group_repository):
        self.group_repository = group_repository

    def get_all_groups(self):
        return self.group_repository.get_all_groups()

    def create_group(self, group_name):
        # Here you can add any business logic before creating a group
        self.group_repository.create_group(group_name)

    def get_group_by_id(self, group_id):
        return self.group_repository.get_group_by_id(group_id)
    