if (!PollManager.redirectIfMissingToken("admin", "/admin/login")) {

    const tableBody = document.getElementById("pollTableBody");


    function statusBadge(status) {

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


    function resultBadge(isDeclared) {

        return isDeclared
            ? `<span class="badge bg-success">Declared</span>`
            : `<span class="badge bg-warning">Pending</span>`;
    }


    async function loadPolls() {

        const response = await fetch(
            "/admin/api/polls",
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


        result.data.forEach(poll => {

            tableBody.innerHTML += `

                <tr>
                    <td>${poll.poll_id}</td>
                    <td>${PollManager.escapeHtml(poll.title)}</td>
                    <td>${statusBadge(poll.status)}</td>
                    <td>${resultBadge(poll.result_declared)}</td>
                    <td>
                        <a
                            href="/admin/polls-page/${poll.poll_id}"
                            class="btn btn-sm btn-primary"
                        >
                            View
                        </a>
                    </td>
                </tr>
            `;
        });
    }


    loadPolls();
}
