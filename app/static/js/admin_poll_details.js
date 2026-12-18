if (!PollManager.redirectIfMissingToken("admin", "/admin/login")) {

    const pollId = PollManager.pollIdFromPath();
    const tableBody = document.getElementById("candidateTableBody");

    if (!pollId) {
        alert("Invalid poll ID in URL");
        throw new Error("Missing poll ID");
    }


    const links = {
        addPartyBtn: `/admin/polls/${pollId}/parties`,
        addCandidateBtn: `/admin/polls/${pollId}/candidates`,
        uploadVotersBtn: `/admin/polls/${pollId}/upload-voters`,
        viewResultBtn: `/admin/polls/${pollId}/results`,
        viewCandidatesBtn: `/admin/polls/${pollId}/candidates-list`,
        viewVotersBtn: `/admin/polls/${pollId}/voters`
    };


    Object.entries(links).forEach(([id, href]) => {

        document.getElementById(id).href = href;
    });


    function renderStatusBadge(status) {

        const className = status === "ACTIVE"
            ? "bg-success"
            : status === "CLOSED"
                ? "bg-danger"
                : "bg-secondary";

        return `
            <span class="badge ${className}">
                ${PollManager.escapeHtml(status)}
            </span>
        `;
    }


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


        tableBody.innerHTML = "";


        result.data.candidates.forEach(candidate => {

            tableBody.innerHTML += `
                <tr>
                    <td>${candidate.candidate_id}</td>
                    <td>${PollManager.escapeHtml(candidate.candidate_name)}</td>
                    <td>${PollManager.escapeHtml(candidate.party_name)}</td>
                </tr>
            `;
        });
    }


    async function loadPollDetails() {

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


        const poll = result.data;


        document.getElementById("pollTitle").textContent = poll.title;
        document.getElementById("pollDescription").textContent =
            poll.description || "-";
        document.getElementById("pollStatus").innerHTML =
            renderStatusBadge(poll.status);
        document.getElementById("resultStatus").innerHTML = poll.result_declared
            ? `<span class="badge bg-success">Declared</span>`
            : `<span class="badge bg-warning">Pending</span>`;

        loadCandidates();
    }


    async function postPollAction(action, confirmFn) {

        if (!confirmFn()) {

            return;
        }


        const response = await fetch(
            `/admin/api/polls/${pollId}/${action}`,
            {
                method: "POST",
                headers: PollManager.authHeaders("admin")
            }
        );

        const result = await response.json();

        alert(
            result.success
                ? result.data.message
                : result.message
        );

        loadPollDetails();
    }


    document
        .getElementById("startPollBtn")
        .addEventListener(
            "click",
            () => postPollAction("start", confirmStartPoll)
        );

    document
        .getElementById("stopPollBtn")
        .addEventListener(
            "click",
            () => postPollAction("stop", confirmStopPoll)
        );

    document
        .getElementById("declareResultBtn")
        .addEventListener(
            "click",
            () => postPollAction("declare-result", confirmDeclareResult)
        );


    loadPollDetails();
}
