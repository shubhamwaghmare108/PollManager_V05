const resultRole = window.location.pathname.startsWith("/admin/")
    ? "admin"
    : "voter";

const resultLoginPath = resultRole === "admin"
    ? "/admin/login"
    : "/voter/login";


if (!PollManager.redirectIfMissingToken(resultRole, resultLoginPath)) {

    const pollId = PollManager.pollIdFromPath();

    let resultChart = null;


    function formatPercent(value) {

        return `${Number(value || 0).toFixed(2)}%`;
    }


    async function loadResults() {

        const response = await fetch(
            `/${resultRole}/api/polls/${pollId}/results`,
            {
                headers: PollManager.authHeaders(resultRole)
            }
        );

        const result = await response.json();


        if (!result.success) {

            alert(result.message);

            return;
        }


        renderResults(result.data);
    }


    function renderResults(data) {

        const poll = data.poll || {};
        const summary = data.summary || {};
        const candidates = data.candidates || [];


        document.getElementById("pollTitle").textContent =
            poll.title || "Poll Result";
        document.getElementById("pollDescription").textContent =
            poll.description || "No description available.";
        document.getElementById("resultStatus").textContent =
            poll.result_declared
                ? "RESULT DECLARED"
                : (poll.status || "CLOSED");
        document.getElementById("totalVotes").textContent =
            summary.total_votes || 0;
        document.getElementById("eligibleVoters").textContent =
            summary.total_eligible_voters || 0;
        document.getElementById("turnout").textContent =
            formatPercent(summary.turnout_percentage);
        document.getElementById("candidateCount").textContent =
            summary.total_candidates || candidates.length;
        document.getElementById("tieNotice").textContent =
            summary.is_tie
                ? "Top position is tied by vote count."
                : "";


        renderWinner(
            data.winner,
            summary
        );

        renderTable(candidates);
        renderChart(candidates);
    }


    function renderWinner(winner, summary) {

        const section = document.getElementById("winnerSection");


        if (!winner) {

            section.innerHTML = `
                <div class="winner-eyebrow">No Winner Yet</div>
                <h3 class="mb-2">No votes were cast</h3>
                <p class="text-muted mb-0">
                    The result has been declared, but this poll did not record any votes.
                </p>
            `;

            return;
        }


        section.innerHTML = `
            <div class="winner-eyebrow">Winning Candidate</div>
            <h3 class="winner-name">
                ${PollManager.escapeHtml(winner.candidate_name)}
            </h3>
            <div class="winner-party">
                ${PollManager.escapeHtml(winner.party_name || "Independent")}
            </div>
            <div class="winner-metrics">
                <div>
                    <span>Votes</span>
                    <strong>${winner.votes}</strong>
                </div>
                <div>
                    <span>Vote Share</span>
                    <strong>${formatPercent(winner.vote_percentage)}</strong>
                </div>
            </div>
            <p class="winner-manifesto">
                ${PollManager.escapeHtml(winner.manifesto || "No manifesto added for this candidate.")}
            </p>
            ${
                summary.is_tie
                    ? `<div class="alert alert-warning mt-3 mb-0">
                        This result has a tie at the top by vote count.
                    </div>`
                    : ""
            }
        `;
    }


    function renderTable(candidates) {

        const tableBody = document.getElementById("resultTableBody");

        tableBody.innerHTML = "";


        if (candidates.length === 0) {

            tableBody.innerHTML = `
                <tr>
                    <td colspan="5" class="text-center text-muted py-4">
                        No candidates found for this poll.
                    </td>
                </tr>
            `;

            return;
        }


        candidates.forEach(candidate => {

            tableBody.innerHTML += `
                <tr>
                    <td>
                        <span class="rank-pill">${candidate.rank}</span>
                    </td>
                    <td>
                        <strong>
                            ${PollManager.escapeHtml(candidate.candidate_name)}
                        </strong>
                    </td>
                    <td>
                        ${PollManager.escapeHtml(candidate.party_name || "Independent")}
                    </td>
                    <td>${candidate.votes}</td>
                    <td>
                        <div class="vote-share">
                            <span>${formatPercent(candidate.vote_percentage)}</span>
                            <div class="vote-share-track">
                                <div
                                    class="vote-share-fill"
                                    style="width: ${candidate.vote_percentage || 0}%"
                                ></div>
                            </div>
                        </div>
                    </td>
                </tr>
            `;
        });
    }


    function renderChart(candidates) {

        const ctx = document.getElementById("resultChart");

        if (resultChart) {
            resultChart.destroy();
            resultChart = null;
        }

        resultChart = new Chart(ctx, {
            type: "bar",
            data: {
                labels: candidates.map(
                    candidate => candidate.candidate_name
                ),
                datasets: [
                    {
                        label: "Votes",
                        data: candidates.map(
                            candidate => candidate.votes
                        ),
                        backgroundColor: "#2563eb",
                        borderRadius: 6,
                        maxBarThickness: 42
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            precision: 0
                        }
                    },
                    x: {
                        ticks: {
                            maxRotation: 0,
                            autoSkip: false
                        }
                    }
                }
            }
        });
    }


    loadResults();
}
