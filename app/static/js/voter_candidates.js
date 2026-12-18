if (!PollManager.redirectIfMissingToken("voter", "/voter/login")) {

    const pollId = PollManager.pollIdFromPath();
    const container = document.getElementById("candidateContainer");


    async function castVote(candidateId) {

        if (!confirmVote()) {

            return;
        }


        const response = await fetch(
            `/voter/api/polls/${pollId}/vote`,
            {
                method: "POST",
                headers: PollManager.jsonHeaders("voter"),
                body: JSON.stringify({
                    candidate_id: candidateId
                })
            }
        );

        const result = await response.json();


        if (result.success) {

            alert("Vote cast successfully");
            window.location.href = "/voter/dashboard";

        } else {

            alert(result.message);
        }
    }


    function renderCandidates(candidates) {

        container.innerHTML = "";


        if (candidates.length === 0) {

            container.innerHTML = `
                <div class="col-12">
                    <div class="empty-state">
                        <h5>No candidates available</h5>
                        <p>This poll does not have candidates yet.</p>
                    </div>
                </div>
            `;

            return;
        }


        candidates.forEach(candidate => {

            container.innerHTML += `
                <div class="col-md-4 mb-4">
                    <div class="card candidate-card h-100">
                        <div class="card-body d-flex flex-column">
                            <h4 class="card-title">
                                ${PollManager.escapeHtml(candidate.candidate_name)}
                            </h4>
                            <p class="card-text">
                                <strong>Party:</strong>
                                ${PollManager.escapeHtml(candidate.party_name)}
                            </p>
                            <p class="card-text flex-grow-1">
                                ${PollManager.escapeHtml(candidate.manifesto || "No manifesto")}
                            </p>
                            <button
                                class="btn btn-success mt-auto vote-btn"
                                data-candidate-id="${candidate.candidate_id}"
                            >
                                Vote
                            </button>
                        </div>
                    </div>
                </div>
            `;
        });
    }


    async function loadCandidates() {

        const response = await fetch(
            `/voter/api/polls/${pollId}/candidates`,
            {
                headers: PollManager.authHeaders("voter")
            }
        );

        const result = await response.json();


        if (!result.success) {

            alert(result.message);

            return;
        }


        renderCandidates(result.data || []);
    }


    container.addEventListener("click", event => {

        const button = event.target.closest(".vote-btn");


        if (!button) {

            return;
        }


        castVote(
            button.dataset.candidateId
        );
    });


    loadCandidates();
}
