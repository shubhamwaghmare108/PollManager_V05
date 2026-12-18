const superAdminApi = {

    async request(path, options = {}) {

        const response = await fetch(
            path,
            {
                ...options,
                headers: {
                    ...PollManager.jsonHeaders("super_admin"),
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


function statCard(label, value, icon) {

    return `
        <div class="col-md-4 col-xl-2">
            <div class="card dashboard-card h-100">
                <i class="bi ${icon} fs-3 text-primary"></i>
                <h6 class="text-muted mt-2">${label}</h6>
                <h2>${value}</h2>
            </div>
        </div>
    `;
}


async function loadDashboard() {

    if (PollManager.redirectIfMissingToken("super_admin", "/admin/login")) {

        return;
    }

    const [
        stats,
        organizations,
        admins,
        subscriptions
    ] = await Promise.all([
        superAdminApi.request("/super-admin/api/dashboard"),
        superAdminApi.request("/super-admin/api/organizations"),
        superAdminApi.request("/super-admin/api/admins"),
        superAdminApi.request("/super-admin/api/subscriptions")
    ]);

    document.getElementById("superAdminStats").innerHTML = [
        statCard("Orgs", stats.organizations, "bi-buildings"),
        statCard("Admins", stats.admins, "bi-person-badge"),
        statCard("Voters", stats.voters, "bi-people"),
        statCard("Polls", stats.polls, "bi-bar-chart"),
        statCard("Candidates", stats.candidates, "bi-person-vcard"),
        statCard("Plans", stats.subscriptions, "bi-credit-card")
    ].join("");

    document.getElementById("organizationTableBody").innerHTML =
        organizations.map(organization => `
            <tr>
                <td>
                    <strong>${PollManager.escapeHtml(organization.name)}</strong>
                    <div class="text-muted small">${PollManager.escapeHtml(organization.email || "")}</div>
                </td>
                <td>${PollManager.escapeHtml(organization.subscription_plan)}</td>
                <td>
                    <span class="badge ${organization.is_active ? "bg-success" : "bg-secondary"}">
                        ${organization.is_active ? "Active" : "Inactive"}
                    </span>
                </td>
            </tr>
        `).join("") || `
            <tr>
                <td colspan="3" class="text-muted">No organizations</td>
            </tr>
        `;

    document.getElementById("adminList").innerHTML =
        admins.slice(0, 8).map(admin => `
            <div class="d-flex justify-content-between border-bottom py-2">
                <div>
                    <strong>${PollManager.escapeHtml(admin.username)}</strong>
                    <div class="text-muted small">${PollManager.escapeHtml(admin.email || "")}</div>
                </div>
                <span class="badge ${admin.is_super_admin ? "bg-dark" : "bg-primary"}">
                    ${admin.is_super_admin ? "Super" : "Admin"}
                </span>
            </div>
        `).join("") || `<div class="text-muted">No admins</div>`;

    document.getElementById("subscriptionList").innerHTML =
        subscriptions.slice(0, 8).map(subscription => `
            <div class="d-flex justify-content-between border-bottom py-2">
                <div>
                    <strong>${PollManager.escapeHtml(subscription.plan_name)}</strong>
                    <div class="text-muted small">${PollManager.escapeHtml(subscription.billing_cycle)}</div>
                </div>
                <span class="badge ${subscription.is_active ? "bg-success" : "bg-secondary"}">
                    ${PollManager.escapeHtml(subscription.status)}
                </span>
            </div>
        `).join("") || `<div class="text-muted">No subscriptions</div>`;
}


async function createOrganization(event) {

    event.preventDefault();

    try {

        await superAdminApi.request(
            "/super-admin/api/organizations",
            {
                method: "POST",
                body: JSON.stringify({
                    name: document.getElementById("organizationName").value,
                    slug: document.getElementById("organizationSlug").value,
                    email: document.getElementById("organizationEmail").value
                })
            }
        );

        event.target.reset();
        await loadDashboard();

    } catch (error) {

        alert(error.message);
    }
}


document.addEventListener("DOMContentLoaded", () => {

    loadDashboard().catch(error => {

        alert(error.message);
    });

    document
        .getElementById("organizationForm")
        .addEventListener("submit", createOrganization);

    document
        .getElementById("superAdminLogoutBtn")
        .addEventListener("click", () => {

            PollManager.logout(
                "super_admin",
                "/admin/login"
            );
        });
});
