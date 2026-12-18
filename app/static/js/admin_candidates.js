if (!PollManager.redirectIfMissingToken("admin", "/admin/login")) {

    const pollId = PollManager.pollIdFromPath();

    document.getElementById("addCandidateBtn").href =
        `/admin/polls/${pollId}/candidates`;


    async function loadCandidates() {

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


        const tableBody = document.getElementById("candidateTableBody");
        const candidates = result.data.candidates;

        tableBody.innerHTML = "";


        if (candidates.length === 0) {

            tableBody.innerHTML = `
                <tr>
                    <td colspan="4">
                        <div class="text-center py-3">
                            No candidates available.
                        </div>
                    </td>
                </tr>
            `;

            return;
        }


        candidates.forEach(candidate => {

            tableBody.innerHTML += `
                <tr>
                    <td>${candidate.candidate_id}</td>
                    <td>${PollManager.escapeHtml(candidate.candidate_name)}</td>
                    <td>${PollManager.escapeHtml(candidate.party_name)}</td>
                    <td>${PollManager.escapeHtml(candidate.manifesto || "-")}</td>
                </tr>
            `;
        });
    }


    loadCandidates();
}
