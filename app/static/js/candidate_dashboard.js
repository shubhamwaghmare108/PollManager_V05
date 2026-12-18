const candidateApi = {

    async request(path, options = {}) {

        const response = await fetch(
            path,
            {
                ...options,
                headers: {
                    ...PollManager.jsonHeaders("candidate"),
                    ...(options.headers || {})
                }
            }
        );

        const result = await response.json();

        if (!result.success) {

            throw new Error(result.message);
        }

        return result.data;
    }
};


function setText(id, value) {

    const element = document.getElementById(id);

    if (element) {

        element.textContent = value;
    }
}


async function loadCandidateDashboard() {

    if (PollManager.redirectIfMissingToken("candidate", "/candidate/login")) {

        return;
    }

    const [profile, poll, result] = await Promise.all([
        candidateApi.request("/candidate/api/profile"),
        candidateApi.request("/candidate/api/poll"),
        candidateApi.request("/candidate/api/result")
    ]);

    setText(
        "candidatePollTitle",
        poll.title || ""
    );

    setText(
        "candidateVoteCount",
        result.total_votes || 0
    );

    setText(
        "candidateVoteShare",
        `${result.vote_percentage || 0}%`
    );

    setText(
        "candidateRank",
        result.rank || "-"
    );

    document.getElementById("candidateName").value =
        profile.candidate_name || "";

    document.getElementById("candidatePhotoUrl").value =
        profile.photo_url || "";

    document.getElementById("candidateManifesto").value =
        profile.manifesto || "";

    document.getElementById("candidatePollPanel").innerHTML = `
        <div class="mb-3">
            <span class="badge bg-dark">${PollManager.escapeHtml(poll.status)}</span>
            ${
                poll.result_declared
                    ? '<span class="badge bg-success ms-2">Result declared</span>'
                    : ''
            }
        </div>
        <h4>${PollManager.escapeHtml(poll.title)}</h4>
        <p class="text-muted">${PollManager.escapeHtml(poll.description || "")}</p>
        <div class="row g-3 mt-2">
            <div class="col-sm-4">
                <div class="result-stat">
                    <span>Candidates</span>
                    <strong>${poll.total_candidates || 0}</strong>
                </div>
            </div>
            <div class="col-sm-4">
                <div class="result-stat">
                    <span>Voters</span>
                    <strong>${poll.total_voters || 0}</strong>
                </div>
            </div>
            <div class="col-sm-4">
                <div class="result-stat">
                    <span>Votes</span>
                    <strong>${poll.total_votes || 0}</strong>
                </div>
            </div>
        </div>
    `;
}


async function saveCandidateProfile(event) {

    event.preventDefault();

    try {

        const profile = await candidateApi.request(
            "/candidate/api/profile",
            {
                method: "PATCH",
                body: JSON.stringify({
                    candidate_name: document.getElementById("candidateName").value,
                    photo_url: document.getElementById("candidatePhotoUrl").value,
                    manifesto: document.getElementById("candidateManifesto").value
                })
            }
        );

        document.getElementById("candidateManifesto").value =
            profile.manifesto || "";

        alert("Profile updated");

    } catch (error) {

        alert(error.message);
    }
}


document.addEventListener("DOMContentLoaded", () => {

    loadCandidateDashboard().catch(error => {

        alert(error.message);
    });

    document
        .getElementById("candidateProfileForm")
        .addEventListener("submit", saveCandidateProfile);

    document
        .getElementById("candidateLogoutBtn")
        .addEventListener("click", () => {

            PollManager.logout(
                "candidate",
                "/candidate/login"
            );
        });
});
