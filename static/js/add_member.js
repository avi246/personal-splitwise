const addMemberButton = document.getElementById("add-member-button");
const addMemberDialog = document.getElementById("add-member-dialog");
const cancelAddMember = document.getElementById("cancel-add-member");
const addMemberForm = document.getElementById("add-member-form");
const membersList = document.getElementById("members-list");
const addedMembersList = document.getElementById("added-members-list");
const addMemberError = document.getElementById("add-member-error");

function resetAddMemberDialog(){
    addMemberForm.reset();
    addMemberError.textContent = "";
    addedMembersList.innerHTML = "";
}

addMemberForm.addEventListener("submit", async function(event){
    event.preventDefault();

    const formData = new FormData(addMemberForm);

    const response = await fetch(addMemberForm.action, {
        method: "POST",
        body: formData
    });
    if (response.ok) {
        const member = await response.json();
        
        const memberItem = document.createElement("li");
        memberItem.textContent = `${member.name} (${member.email})`;

        membersList.appendChild(memberItem);

        const addedMemberItem = document.createElement("li");
        addedMemberItem.textContent = `${member.name} (${member.email})`;

        addedMembersList.appendChild(addedMemberItem);

        addMemberForm.reset();

        addMemberError.textContent = "";
    } else {
        const errorData = await response.json();
        addMemberError.textContent = errorData.error;
    }
});

    addMemberButton.addEventListener("click", function() {
    addMemberDialog.showModal();
});

cancelAddMember.addEventListener("click", function() {
    resetAddMemberDialog();
    addMemberDialog.close();
});