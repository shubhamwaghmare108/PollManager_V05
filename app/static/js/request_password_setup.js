const requestSetupConfigs = {
    candidateRequestPasswordSetupForm: {
        endpoint: "/auth/candidate/request-password-setup",
        successRedirect: "/candidate/login"
    },
    superAdminRequestPasswordSetupForm: {
        endpoint: "/auth/super-admin/request-password-setup",
        successRedirect: "/admin/login"
    }
};

async function handleRequestPasswordSetup(event, config) {
    event.preventDefault();

    const email = document.getElementById("email").value.trim();

    const response = await fetch(
        config.endpoint,
        {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ email })
        }
    );

    const result = await response.json();

    if (!result.success) {
        alert(result.message);
        return;
    }

    alert(result.data.message);
    window.location.href = config.successRedirect;
}

Object.entries(requestSetupConfigs).forEach(([formId, config]) => {
    const form = document.getElementById(formId);

    if (form) {
        form.addEventListener(
            "submit",
            event => handleRequestPasswordSetup(event, config)
        );
    }
});
