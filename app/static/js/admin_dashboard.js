if (!PollManager.redirectIfMissingToken("admin", "/admin/login")) {

    const tableBody = document.getElementById("pollTableBody");


    function statusClass(status) {

        if (status === "ACTIVE") {

            return "bg-success";
        }


        if (status === "CLOSED") {

            return "bg-danger";
        }


        return "bg-secondary";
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


        const polls = result.data;


        document.getElementById("totalPolls").textContent =
            polls.length;

        document.getElementById("activePolls").textContent =
            polls.filter(poll => poll.status === "ACTIVE").length;

        document.getElementById("closedPolls").textContent =
            polls.filter(poll => poll.status === "CLOSED").length;


        tableBody.innerHTML = "";


        polls.forEach(poll => {

            tableBody.innerHTML += `

                <tr>
                    <td>${poll.poll_id}</td>
                    <td>${PollManager.escapeHtml(poll.title)}</td>
                    <td>
                        <span class="badge ${statusClass(poll.status)}">
                            ${PollManager.escapeHtml(poll.status)}
                        </span>
                    </td>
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


    document
        .getElementById("logoutBtn")
        .addEventListener("click", () => {

            PollManager.logout(
                "admin",
                "/admin/login"
            );
        });


    loadPolls();
}
