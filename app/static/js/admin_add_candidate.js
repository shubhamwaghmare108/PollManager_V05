if (!PollManager.redirectIfMissingToken("admin", "/admin/login")) {

    const pollId = PollManager.pollIdFromPath();
    const form = document.getElementById("candidateForm");
    const partySelect = document.getElementById("partyId");


    async function loadParties() {

        const response = await fetch(
            `/admin/api/polls/${pollId}`,
            {
                headers: PollManager.authHeaders("admin")
            }
        );

        const result = await response.json();


        if (!result.success) {

            return;
        }


        result.data.parties.forEach(party => {

            partySelect.innerHTML += `
                <option value="${party.party_id}">
                    ${PollManager.escapeHtml(party.party_name)}
                </option>
            `;
        });
    }


    form.addEventListener("submit", async event => {

        event.preventDefault();


        const response = await fetch(
            `/admin/api/polls/${pollId}/candidates`,
            {
                method: "POST",
                headers: PollManager.jsonHeaders("admin"),
                body: JSON.stringify({
                    candidate_name: document.getElementById("candidateName").value,
                    party_id: partySelect.value,
                    manifesto: document.getElementById("manifesto").value
                })
            }
        );

        const result = await response.json();


        if (result.success) {

            alert("Candidate added successfully");
            form.reset();
            document.getElementById("candidateName").focus();

        } else {

            alert(result.message);
        }
    });


    loadParties();
}
