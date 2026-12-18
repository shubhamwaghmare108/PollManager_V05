// Voter dashboard controller.
// Keeps API calls and DOM rendering out of the Jinja template so the page is
// easier to read, test, and explain.

const elements = {

    pollContainer: document.getElementById(
        "pollContainer"
    ),

    resultsSection: document.getElementById(
        "resultsSection"
    ),

    resultsContainer: document.getElementById(
        "resultsContainer"
    ),

    changePasswordForm: document.getElementById(
        "changePasswordForm"
    ),

    changePasswordBtn: document.getElementById(
        "changePasswordBtn"
    ),

    passwordFeedback: document.getElementById(
        "passwordFeedback"
    ),

    passwordStatusCard: document.getElementById(
        "passwordStatusCard"
    ),

    sendSetupLinkBtn: document.getElementById(
        "sendSetupLinkBtn"
    ),

    profileInfo: document.getElementById(
        "profileInfo"
    ),

    logoutBtn: document.getElementById(
        "logoutBtn"
    )
};


const escapeHtml = PollManager.escapeHtml;


function renderActivePollEmptyState() {

    elements.pollContainer.innerHTML = `

        <div class="col-12">

            <div class="empty-state">

                <h5>
                    No active polls right now
                </h5>

                <p>
                    You do not have any open polls to vote in at the moment. Declared results are still available below.
                </p>

            </div>

        </div>
    `;
}


function renderActivePollErrorState() {

    elements.pollContainer.innerHTML = `

        <div class="col-12">

            <div class="empty-state empty-state-error">

                <h5>
                    Active polls could not be loaded
                </h5>

                <p>
                    Please refresh the dashboard or sign in again.
                </p>

            </div>

        </div>
    `;
}


function renderActivePolls(polls) {

    elements.pollContainer.innerHTML = "";


    if (polls.length === 0) {

        renderActivePollEmptyState();

        return;
    }


    polls.forEach(poll => {

        elements.pollContainer.innerHTML += `

            <div class="col-md-4 mb-4">

                <div class="card candidate-card h-100">

                    <div class="card-body d-flex flex-column">

                        <h5 class="card-title">
                            ${escapeHtml(poll.title)}
                        </h5>

                        <p class="card-text flex-grow-1">
                            ${escapeHtml(poll.description || "No description")}
                        </p>

                        <span class="badge bg-success mb-3">
                            ${escapeHtml(poll.status)}
                        </span>

                        <a
                            href="/voter/polls/${poll.poll_id}"
                            class="btn btn-primary mt-auto"
                        >
                            View Candidates
                        </a>

                    </div>

                </div>

            </div>
        `;
    });
}


function renderDeclaredResults(polls) {

    elements.resultsContainer.innerHTML = "";


    if (polls.length === 0) {

        elements.resultsSection.style.display = "none";

        return;
    }


    elements.resultsSection.style.display = "";


    polls.forEach(poll => {

        elements.resultsContainer.innerHTML += `

            <div class="col-md-4 mb-4">

                <div class="card h-100">

                    <div class="card-body d-flex flex-column">

                        <h5 class="card-title">
                            ${escapeHtml(poll.title)}
                        </h5>

                        <p class="card-text text-muted small flex-grow-1">
                            ${escapeHtml(poll.description || "No description")}
                        </p>

                        <span class="badge bg-danger mb-3">
                            ${escapeHtml(poll.status)}
                        </span>

                        <a
                            href="/voter/polls/${poll.poll_id}/result"
                            class="btn btn-info mt-auto"
                        >
                            View Results
                        </a>

                    </div>

                </div>

            </div>
        `;
    });
}


async function loadPolls() {

    try {

        const response = await fetch(
            "/voter/api/polls",
            {
                headers: PollManager.authHeaders("voter")
            }
        );

        const result = await response.json();


        if (!result.success) {

            renderActivePollErrorState();

            return;
        }


        renderActivePolls(
            result.data || []
        );

    } catch(error) {

        console.error(error);

        renderActivePollErrorState();
    }
}


async function loadResults() {

    try {

        const response = await fetch(
            "/voter/api/polls/results",
            {
                headers: PollManager.authHeaders("voter")
            }
        );

        const result = await response.json();


        if (!result.success) {

            elements.resultsSection.style.display = "none";

            return;
        }


        const resultPolls = (result.data || []).filter(
            poll => (
                poll.status === "CLOSED" &&
                poll.result_declared
            )
        );


        renderDeclaredResults(
            resultPolls
        );

    } catch(error) {

        console.error(error);

        elements.resultsSection.style.display = "none";
    }
}


async function loadProfile() {
    try {
        const response = await fetch(
            "/voter/api/profile",
            {
                headers: PollManager.authHeaders("voter")
            }
        );

        const result = await response.json();

        if (!result.success) {
            renderProfile(null);
            return;
        }

        renderProfile(result.data);
        showPasswordSetupRequired(result.data.password_change_required === true);
    } catch (error) {
        console.error(error);
        renderProfile(null);
    }
}


function renderProfile(profile) {

    if (!profile) {

        elements.profileInfo.textContent = "Welcome to your voter dashboard.";

        return;
    }

    const statusLabel = profile.password_change_required
        ? "Password setup required"
        : "Account active";

    elements.profileInfo.innerHTML = `
        <strong>${escapeHtml(profile.full_name || profile.email)}</strong>
        &middot; ${escapeHtml(statusLabel)}
        &middot; Voter ID ${escapeHtml(profile.voter_id)}
    `;
}


function showPasswordSetupRequired(enabled) {

    if (!elements.passwordStatusCard) {
        return;
    }

    elements.passwordStatusCard.classList.toggle(
        "d-none",
        !enabled
    );
}


async function requestPasswordSetup() {

    try {
        elements.sendSetupLinkBtn.disabled = true;
        elements.sendSetupLinkBtn.textContent = "Sending...";

        const response = await fetch(
            "/voter/api/request-password-setup",
            {
                method: "POST",
                headers: {
                    ...PollManager.authHeaders("voter"),
                    "Content-Type": "application/json"
                }
            }
        );

        const result = await response.json();

        if (!result.success) {
            setPasswordFeedback(
                result.message || "Could not send password setup link.",
                "text-danger"
            );
            return;
        }

        setPasswordFeedback(
            result.data.message || "Password setup link sent to your email.",
            "text-success"
        );

        showPasswordSetupRequired(false);

    } catch (error) {
        console.error(error);

        setPasswordFeedback(
            "Could not send password setup link.",
            "text-danger"
        );
    } finally {
        elements.sendSetupLinkBtn.disabled = false;
        elements.sendSetupLinkBtn.textContent = "Send Password Setup Link";
    }
}


function setPasswordFeedback(message, className) {

    elements.passwordFeedback.textContent = message;
    elements.passwordFeedback.className = "password-feedback";


    if (className) {

        elements.passwordFeedback.classList.add(
            className
        );
    }
}


async function handlePasswordChange(event) {

    event.preventDefault();


    const currentPassword = document.getElementById(
        "currentPassword"
    ).value;

    const newPassword = document.getElementById(
        "newPassword"
    ).value;

    const confirmPassword = document.getElementById(
        "confirmPassword"
    ).value;


    setPasswordFeedback(
        "",
        ""
    );


    if (newPassword !== confirmPassword) {

        setPasswordFeedback(
            "New passwords do not match.",
            "text-danger"
        );

        return;
    }


    elements.changePasswordBtn.disabled = true;
    elements.changePasswordBtn.textContent = "Updating...";


    try {

        const response = await fetch(
            "/voter/api/change-password",
            {
                method: "POST",
                headers: {
                    ...PollManager.authHeaders("voter"),
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    current_password: currentPassword,
                    new_password: newPassword,
                    confirm_password: confirmPassword
                })
            }
        );

        const result = await response.json();


        if (!result.success) {

            setPasswordFeedback(
                result.message ||
                    "Password could not be changed.",
                "text-danger"
            );

            return;
        }


        setPasswordFeedback(
            result.data.message,
            "text-success"
        );

        event.target.reset();

        setTimeout(() => {
            logout();
        }, 1200);

    } catch(error) {

        console.error(error);

        setPasswordFeedback(
            "Password could not be changed.",
            "text-danger"
        );

    } finally {

        elements.changePasswordBtn.disabled = false;
        elements.changePasswordBtn.textContent = "Update Password";
    }
}


function logout() {

    PollManager.logout(
        "voter",
        "/voter/login"
    );
}


function initializeDashboard() {

    if (!PollManager.hasSession("voter")) {

        window.location.href = "/voter/login";

        return;
    }


    elements.changePasswordForm.addEventListener(
        "submit",
        handlePasswordChange
    );

    elements.logoutBtn.addEventListener(
        "click",
        logout
    );

    if (elements.sendSetupLinkBtn) {
        elements.sendSetupLinkBtn.addEventListener(
            "click",
            requestPasswordSetup
        );
    }

    loadProfile();
    loadPolls();
    loadResults();
}


initializeDashboard();
