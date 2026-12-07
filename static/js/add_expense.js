const addExpenseButton = document.getElementById("add-expense-button");
const addExpenseDialog = document.getElementById("add-expense-dialog");
const cancelAddExpense = document.getElementById("cancel-add-expense");
const addExpenseForm = document.getElementById("add-expense-form");
const payerCheckboxes = document.querySelectorAll(".payer-checkbox");
const payerError = document.getElementById("payer-error");

const splitTypeSelect = document.getElementById("split-type");
const participantsSection = document.getElementById("participants-section");

function renderParticipants(){
    const splitType = splitTypeSelect.value;

    participantsSection.innerHTML = "";

    members.forEach(function(member) {
        const participantRow = document.createElement("div");
        participantRow.className = "participant-row";

        const label = document.createElement("label");

        const checkbox = document.createElement("input");
        checkbox.type = "checkbox";
        checkbox.className = "participant-checkbox";
        checkbox.name = "participant_user_id";
        checkbox.value = member.id;

        label.appendChild(checkbox);
        label.appendChild(document.createTextNode(` ${member.name} (${member.email})`));

        participantRow.appendChild(label);

        if (splitType !== "equal") {
            const splitValueInput = document.createElement("input");

            splitValueInput.type = "number";
            splitValueInput.className = "participant-split-value";
            splitValueInput.disabled = true;
            splitValueInput.min = "0";
            splitValueInput.step = "0.01";
            splitValueInput.name = "participant_split_value";

            if (splitType === "exact") {
                splitValueInput.placeholder = "Amount";
            } else if (splitType === "percentage") {
                splitValueInput.placeholder = "Percentage";
            } else if (splitType === "shares") {
                splitValueInput.placeholder = "Shares";
                splitValueInput.step = "1";
            }
            participantRow.appendChild(splitValueInput);
        }

        participantsSection.appendChild(participantRow);

    });
}

function setupParticipantCheckboxes(){
    const participantCheckboxes = document.querySelectorAll(".participant-checkbox");

    participantCheckboxes.forEach(function(checkbox) {
        checkbox.addEventListener("change", function() {
            const participantRow = checkbox.closest(".participant-row");
            const splitValueInput = participantRow.querySelector(".participant-split-value");

            if (splitValueInput === null) {
                return;
            }

            if (checkbox.checked) {
                splitValueInput.disabled = false;
            } else {
                splitValueInput.disabled = true;
                splitValueInput.value = "";
            }

        });
    });
}

splitTypeSelect.addEventListener("change", function() {
    renderParticipants();
    setupParticipantCheckboxes();
});

renderParticipants();
setupParticipantCheckboxes();

payerCheckboxes.forEach(function(checkbox) {
    checkbox.addEventListener("change", function() {
        const payerRow = checkbox.closest(".payer-row");
        const payerAmountInput = payerRow.querySelector(".payer-amount");

        if (checkbox.checked){
            payerAmountInput.disabled = false;
        } else {
            payerAmountInput.disabled = true;
            payerAmountInput.value = "";
        }
    });
});

function validatePayers() {
    const totalAmount = Number(
        document.getElementById("expense-amount").value
    );

    const selectedPayers = [];
    const payerRows = document.querySelectorAll(".payer-row");

    payerRows.forEach(function(payerRow) {
        const checkbox = payerRow.querySelector(".payer-checkbox");
        const amountInput = payerRow.querySelector(".payer-amount");

        if (checkbox.checked) {
            selectedPayers.push({
                user_id: checkbox.value,
                amount: Number(amountInput.value)
            });
        }
    });

    if (selectedPayers.length === 0) {
        payerError.textContent = "Please select at least one payer.";
        return false;
    }

    for (const payer of selectedPayers) {
        if (!Number.isFinite(payer.amount) || payer.amount <= 0) {
            payerError.textContent =
                "Each selected payer must have a valid amount.";
            return false;
        }
    }

    const totalPaid = selectedPayers.reduce(function(sum, payer) {
        return sum + payer.amount;
    }, 0);

    if (Math.abs(totalPaid - totalAmount) > 0.001) {
        payerError.textContent =
            "The total amount paid by payers must equal the expense amount.";
        return false;
    }

    payerError.textContent = "";
    return true;
}

function collectPayers() {

    const selectedPayers = [];

    const payerRows =
        document.querySelectorAll(".payer-row");

    payerRows.forEach(function(payerRow) {

        const checkbox =
            payerRow.querySelector(".payer-checkbox");

        const amountInput =
            payerRow.querySelector(".payer-amount");

        if (checkbox.checked) {

            selectedPayers.push({
                user_id: Number(checkbox.value),
                amount_paid: Number(amountInput.value)
    
            });
        }
    });

    return selectedPayers;
}

function validateParticipants() {

    const participantCheckboxes =
        document.querySelectorAll(".participant-checkbox");

    const participantError =
        document.getElementById("participant-error");

    const splitType =
        splitTypeSelect.value;

    const totalAmount =
        Number(document.getElementById("expense-amount").value);

    const selectedParticipants = [];

    participantCheckboxes.forEach(function(checkbox) {

        if (checkbox.checked) {

            const participantRow =
                checkbox.closest(".participant-row");

            const splitValueInput =
                participantRow.querySelector(
                    ".participant-split-value"
                );

            selectedParticipants.push({
                user_id: checkbox.value,
                input: splitValueInput
            });
        }
    });

    /*
     * Rule 1:
     * At least one participant must be selected.
     */
    if (selectedParticipants.length === 0) {

        participantError.textContent =
            "Please select at least one participant.";

        return false;
    }

    /*
     * Equal split:
     * No values need to be entered.
     */
    if (splitType === "equal") {

        participantError.textContent = "";

        return true;
    }

    /*
     * For all other split types,
     * every selected participant must have a valid value.
     */
    for (const participant of selectedParticipants) {

        const value =
            Number(participant.input.value);

        if (!Number.isFinite(value) || value <= 0) {

            participantError.textContent =
                "Each selected participant must have a valid split value.";

            return false;
        }
    }

    /*
     * Exact amounts:
     * The participant amounts must add up
     * to the total expense amount.
     */
    if (splitType === "exact") {

        const totalSplit =
            selectedParticipants.reduce(function(sum, participant) {

                return sum + Number(participant.input.value);

            }, 0);

        if (Math.abs(totalSplit - totalAmount) > 0.001) {

            participantError.textContent =
                "The total of the participant amounts must equal the expense amount.";

            return false;
        }
    }

    /*
     * Percentages:
     * Each percentage cannot exceed 100,
     * and all percentages together must equal 100.
     */
    if (splitType === "percentage") {

        let totalPercentage = 0;

        for (const participant of selectedParticipants) {

            const percentage =
                Number(participant.input.value);

            if (percentage > 100) {

                participantError.textContent =
                    "A participant's percentage cannot exceed 100%.";

                return false;
            }

            totalPercentage += percentage;
        }

        if (Math.abs(totalPercentage - 100) > 0.001) {

            participantError.textContent =
                "The participant percentages must add up to 100%.";

            return false;
        }
    }

    /*
     * Shares:
     * Shares must be positive whole numbers.
     */
    if (splitType === "shares") {

        for (const participant of selectedParticipants) {

            const shares =
                Number(participant.input.value);

            if (!Number.isInteger(shares) || shares <= 0) {

                participantError.textContent =
                    "Shares must be positive whole numbers.";

                return false;
            }
        }
    }

    participantError.textContent = "";

    return true;
}

function collectParticipants() {

    const selectedParticipants = [];

    const participantCheckboxes =
        document.querySelectorAll(".participant-checkbox");

    participantCheckboxes.forEach(function(checkbox) {

        if (checkbox.checked) {

            const participantRow =
                checkbox.closest(".participant-row");

            const splitValueInput =
                participantRow.querySelector(
                    ".participant-split-value"
                );

            selectedParticipants.push({
                user_id: Number(checkbox.value),
                split_value:
                    splitValueInput === null
                        ? null
                        : Number(splitValueInput.value)
            });
        }
    });

    return selectedParticipants;
}

function collectExpenseData() {

    const expenseData = {

        description:
            document.getElementById("expense-description").value,

        amount:
            Number(document.getElementById("expense-amount").value),

        split_type:
            splitTypeSelect.value,

        payers:
            collectPayers(),

        participants:
            collectParticipants()
    };

    return expenseData;
}

addExpenseForm.addEventListener("submit", async function(event) {
    event.preventDefault();

    const payersValid = validatePayers();
    const participantsValid = validateParticipants();

    if (!payersValid || !participantsValid) {
        return;
    }

    const expenseData = collectExpenseData();

    const response = await fetch(
        window.location.pathname + "/expenses",
        {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(expenseData)
        }
    );

    console.log("Response status:", response.status);
});

addExpenseButton.addEventListener("click", function() {
    addExpenseDialog.showModal();
});

cancelAddExpense.addEventListener("click", function() {
    addExpenseDialog.close();
});