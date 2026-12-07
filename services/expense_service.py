from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from exceptions.expense_exceptions import (
    ExpenseValidationError,
    GroupNotFoundError,
    GroupMembershipError,
)


class ExpenseService:

    VALID_SPLIT_TYPES = {
        "equal", "exact", "percentage", "shares"
    }

    def __init__(self, expense_repository, group_repository):
        self.expense_repository = expense_repository
        self.group_repository = group_repository

    @staticmethod
    def _to_cents(value, field_name):
        try:
            decimal_value = Decimal(str(value))
        except (InvalidOperation, ValueError):
            raise ExpenseValidationError(
                f"{field_name} must be a valid number."
            )

        if not decimal_value.is_finite():
            raise ExpenseValidationError(
                f"{field_name} must be a finite number."
            )

        if decimal_value <= 0:
            raise ExpenseValidationError(
                f"{field_name} must be greater than zero."
            )

        rounded = decimal_value.quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )

        if rounded != decimal_value:
            raise ExpenseValidationError(
                f"{field_name} cannot have more than two decimal places."
            )

        return int(rounded * 100)

    @staticmethod
    def _positive_user_id(value):
        if isinstance(value, bool):
            raise ExpenseValidationError("Invalid user ID.")

        try:
            user_id = int(value)
        except (TypeError, ValueError):
            raise ExpenseValidationError("Invalid user ID.")

        if str(user_id) != str(value) or user_id <= 0:
            raise ExpenseValidationError("Invalid user ID.")

        return user_id

    @staticmethod
    def _allocate(total_cents, weights):
        """Allocate cents proportionally, preserving the exact total."""
        total_weight = sum(weights)

        if total_weight <= 0:
            raise ExpenseValidationError(
                "Split values must have a positive total."
            )

        exact_shares = [
            Decimal(total_cents) * weight / total_weight
            for weight in weights
        ]

        shares = [
            int(value) for value in exact_shares
        ]

        remaining = total_cents - sum(shares)

        # Give leftover cents to the largest fractional remainders.
        order = sorted(
            range(len(weights)),
            key=lambda i: exact_shares[i] - shares[i],
            reverse=True
        )

        for i in order[:remaining]:
            shares[i] += 1

        return shares

    def create_expense(self, group_id, created_by, data):
        if not isinstance(data, dict):
            raise ExpenseValidationError(
                "Request body must be a JSON object."
            )

        title = data.get("description")
        if not isinstance(title, str) or not title.strip():
            raise ExpenseValidationError(
                "Description is required."
            )
        title = title.strip()

        amount_cents = self._to_cents(
            data.get("amount"), "Expense amount"
        )

        split_type = data.get("split_type")
        if split_type not in self.VALID_SPLIT_TYPES:
            raise ExpenseValidationError(
                "Invalid split type."
            )

        group = self.group_repository.get_group_by_id(group_id)
        if group is None:
            raise GroupNotFoundError("Group does not exist.")

        members = self.group_repository.get_group_members(group_id)
        member_ids = {member["id"] for member in members}

        if created_by not in member_ids:
            raise GroupMembershipError(
                "You must belong to this group to add an expense."
            )

        payers_data = data.get("payers")
        participants_data = data.get("participants")

        if not isinstance(payers_data, list) or not payers_data:
            raise ExpenseValidationError(
                "At least one payer is required."
            )

        if not isinstance(participants_data, list) or not participants_data:
            raise ExpenseValidationError(
                "At least one participant is required."
            )

        payers = []
        seen_payers = set()

        for item in payers_data:
            if not isinstance(item, dict):
                raise ExpenseValidationError("Invalid payer data.")

            user_id = self._positive_user_id(item.get("user_id"))
            paid_cents = self._to_cents(
                item.get("amount_paid"), "Payer amount"
            )

            if user_id in seen_payers:
                raise ExpenseValidationError(
                    "A payer can only appear once."
                )
            if user_id not in member_ids:
                raise GroupMembershipError(
                    "Every payer must belong to the group."
                )

            seen_payers.add(user_id)
            payers.append({
                "user_id": user_id,
                "amount_cents": paid_cents
            })

        if sum(p["amount_cents"] for p in payers) != amount_cents:
            raise ExpenseValidationError(
                "Payer amounts must equal the expense amount."
            )

        participants = []
        seen_participants = set()

        for item in participants_data:
            if not isinstance(item, dict):
                raise ExpenseValidationError(
                    "Invalid participant data."
                )

            user_id = self._positive_user_id(item.get("user_id"))

            if user_id in seen_participants:
                raise ExpenseValidationError(
                    "A participant can only appear once."
                )
            if user_id not in member_ids:
                raise GroupMembershipError(
                    "Every participant must belong to the group."
                )

            seen_participants.add(user_id)
            raw_value = item.get("split_value")

            if split_type == "equal":
                value = None
            elif split_type in ("exact", "percentage"):
                try:
                    value = Decimal(str(raw_value))
                except (InvalidOperation, ValueError, TypeError):
                    raise ExpenseValidationError(
                        "Split values must be valid numbers."
                    )

                if not value.is_finite() or value <= 0:
                    raise ExpenseValidationError(
                        "Split values must be positive numbers."
                    )

                if split_type == "exact":
                    cents = self._to_cents(
                        raw_value, "Participant amount"
                    )
                    value = Decimal(cents)

                else:
                    if value > 100:
                        raise ExpenseValidationError(
                            "A percentage cannot exceed 100."
                        )

                    if value.quantize(
                        Decimal("0.01"), rounding=ROUND_HALF_UP
                    ) != value:
                        raise ExpenseValidationError(
                            "Percentages cannot have more than two decimal places."
                        )
            else:
                if isinstance(raw_value, bool):
                    raise ExpenseValidationError("Invalid shares.")
                try:
                    value = int(raw_value)
                except (TypeError, ValueError):
                    raise ExpenseValidationError(
                        "Shares must be positive whole numbers."
                    )
                if str(value) != str(raw_value) or value <= 0:
                    raise ExpenseValidationError(
                        "Shares must be positive whole numbers."
                    )

            participants.append({
                "user_id": user_id,
                "value": value
            })

        if split_type == "equal":
            weights = [Decimal(1)] * len(participants)
        elif split_type == "exact":
            if sum(p["value"] for p in participants) != amount_cents:
                raise ExpenseValidationError(
                    "Exact split amounts must equal the expense amount."
                )
            weights = [p["value"] for p in participants]
        elif split_type == "percentage":
            if sum(p["value"] for p in participants) != Decimal("100"):
                raise ExpenseValidationError(
                    "Percentages must add up to 100."
                )
            weights = [p["value"] for p in participants]
        else:
            weights = [Decimal(p["value"]) for p in participants]

        owed_cents = self._allocate(amount_cents, weights)

        split_details = []
        net_balances = {
            p["user_id"]: 0 for p in participants
        }

        for participant, owed in zip(participants, owed_cents):
            user_id = participant["user_id"]
            net_balances[user_id] -= owed

            if split_type == "equal" or split_type == "exact":
                stored_value = owed / 100
            elif split_type == "percentage":
                stored_value = float(participant["value"])
            else:
                stored_value = participant["value"]

            split_details.append({
                "user_id": user_id,
                "split_value": stored_value
            })

        for payer in payers:
            user_id = payer["user_id"]
            net_balances[user_id] = (
                net_balances.get(user_id, 0)
                + payer["amount_cents"]
            )

        creditors = [
            [user_id, balance]
            for user_id, balance in net_balances.items()
            if balance > 0
        ]
        debtors = [
            [user_id, -balance]
            for user_id, balance in net_balances.items()
            if balance < 0
        ]

        obligations = []
        i = j = 0

        while i < len(debtors) and j < len(creditors):
            debtor_id, debt = debtors[i]
            creditor_id, credit = creditors[j]
            amount = min(debt, credit)

            obligations.append({
                "debtor_id": debtor_id,
                "creditor_id": creditor_id,
                "amount_cents": amount
            })

            debtors[i][1] -= amount
            creditors[j][1] -= amount

            if debtors[i][1] == 0:
                i += 1
            if creditors[j][1] == 0:
                j += 1

        return self.expense_repository.create_expense(
            group_id=group_id,
            created_by=created_by,
            title=title,
            amount_cents=amount_cents,
            split_type=split_type.upper(),
            payers=payers,
            split_details=split_details,
            obligations=obligations
        )
