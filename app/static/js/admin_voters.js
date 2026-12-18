if (!PollManager.redirectIfMissingToken("admin", "/admin/login")) {

    const pollId = PollManager.pollIdFromPath();

    document.getElementById("uploadBtn").href =
        `/admin/polls/${pollId}/upload-voters`;


    async function loadVoters() {

        const response = await fetch(
            `/admin/api/polls/${pollId}`,
            {
                headers: PollManager.authHeaders("admin")
            }
        );

        const result = await response.json();


        if (!result.success) {

            alert(result.message);

            return;
        }


        const tableBody = document.getElementById("voterTableBody");
        const voters = result.data.voters;

        tableBody.innerHTML = "";


        if (voters.length === 0) {

            tableBody.innerHTML = `
                <tr>
                    <td colspan="4">
                        <div class="text-center py-3">
                            No voters added.
                        </div>
                    </td>
                </tr>
            `;

            return;
        }


        voters.forEach(voter => {

            const status = voter.has_voted
                ? `<span class="badge bg-success">Voted</span>`
                : `<span class="badge bg-warning">Not Voted</span>`;

            tableBody.innerHTML += `
                <tr>
                    <td>${voter.voter_id}</td>
                    <td>${PollManager.escapeHtml(voter.name)}</td>
                    <td>${PollManager.escapeHtml(voter.email)}</td>
                    <td>${status}</td>
                </tr>
            `;
        });
    }


    loadVoters();
}
