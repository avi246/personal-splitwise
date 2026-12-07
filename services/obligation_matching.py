def match_debts(net_balances):
    """
    Work out who pays whom for ONE expense.

    net_balances: {user_id: net_cents}
        positive = this person is owed money (paid more than their share)
        negative = this person owes money   (paid less than their share)
        All values together add up to zero.

    Returns a list of {"debtor_id", "creditor_id", "amount_cents"}.

    This function must give the SAME answer every time for the same input.
    Obligations are saved as (debtor, creditor) rows and the amounts are
    recalculated later, so a different answer on a later run would make
    the saved rows and the recalculated amounts disagree.
    That is why people are always processed in order of user id.
    """
    creditors = [
        [user_id, balance]
        for user_id, balance in sorted(net_balances.items())
        if balance > 0
    ]
    debtors = [
        [user_id, -balance]
        for user_id, balance in sorted(net_balances.items())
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
            "amount_cents": amount,
        })

        debtors[i][1] -= amount
        creditors[j][1] -= amount

        if debtors[i][1] == 0:
            i += 1
        if creditors[j][1] == 0:
            j += 1

    return obligations
