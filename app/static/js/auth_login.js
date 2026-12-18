// Handles both login pages. The template only needs to expose a form id.

const loginConfigs = {

    adminLoginForm: {
        endpoint: "/auth/admin/login",
        tokenKey: "admin_token",
        roleKey: "admin_role",
        role: "ADMIN",
        redirectTo: "/admin/dashboard",
        fields: [
            "username",
            "password"
        ]
    },

    candidateLoginForm: {
        endpoint: "/auth/candidate/login",
        tokenKey: "candidate_token",
        roleKey: "candidate_role",
        role: "CANDIDATE",
        redirectTo: "/candidate/dashboard",
        fields: [
            "email",
            "password"
        ]
    },

    voterLoginForm: {
        endpoint: "/auth/voter/login",
        tokenKey: "voter_token",
        roleKey: "voter_role",
        role: "VOTER",
        redirectTo: "/voter/dashboard",
        fields: [
            "email",
            "password"
        ]
    }
};


async function handleLogin(event, config) {

    event.preventDefault();


    const payload = {};


    config.fields.forEach(field => {

        payload[field] = document.getElementById(
            field
        ).value;
    });


    const response = await fetch(
        config.endpoint,
        {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(payload)
        }
    );

    const result = await response.json();


    if (!result.success) {

        alert(result.message);

        return;
    }


    let roleKey = config.roleKey;
    let role = config.role;
    let redirectTo = config.redirectTo;

    if (
        config.role === "ADMIN" &&
        result.data.admin &&
        result.data.admin.is_super_admin
    ) {

        roleKey = "super_admin_role";
        role = "SUPER_ADMIN";
        redirectTo = "/super-admin/dashboard";
    }


    localStorage.setItem(
        roleKey,
        role
    );

    window.location.href = redirectTo;
}


Object.entries(loginConfigs).forEach(([formId, config]) => {

    const form = document.getElementById(formId);


    if (form) {

        form.addEventListener(
            "submit",
            event => handleLogin(
                event,
                config
            )
        );
    }
});
