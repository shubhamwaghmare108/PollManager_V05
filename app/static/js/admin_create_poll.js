if (!PollManager.redirectIfMissingToken("admin", "/admin/login")) {

    document
        .getElementById("createPollForm")
        .addEventListener("submit", async event => {

            event.preventDefault();


            const response = await fetch(
                "/admin/api/polls",
                {
                    method: "POST",
                    headers: PollManager.jsonHeaders("admin"),
                    body: JSON.stringify({
                        title: document.getElementById("title").value,
                        description: document.getElementById("description").value
                    })
                }
            );

            const result = await response.json();


            if (result.success) {

                alert("Poll created successfully");
                window.location.href = "/admin/dashboard";

            } else {

                alert(result.message);
            }
        });
}
