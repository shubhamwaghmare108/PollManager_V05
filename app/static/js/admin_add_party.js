if (!PollManager.redirectIfMissingToken("admin", "/admin/login")) {

    const pollId = PollManager.pollIdFromPath();
    const form = document.getElementById("partyForm");
    const nameInput = document.getElementById("partyName");


    form.addEventListener("submit", async event => {

        event.preventDefault();


        const partyName = nameInput.value.trim();


        if (!partyName) {

            alert("Party name is required");

            return;
        }


        const response = await fetch(
            `/admin/api/polls/${pollId}/parties`,
            {
                method: "POST",
                headers: PollManager.jsonHeaders("admin"),
                body: JSON.stringify({
                    party_name: partyName
                })
            }
        );

        const result = await response.json();


        if (result.success) {

            alert("Party added successfully");
            form.reset();
            nameInput.focus();

        } else {

            alert(result.message || "Failed to add party");
        }
    });
}
