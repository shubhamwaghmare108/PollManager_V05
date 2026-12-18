async function handleSuperAdminPasswordSetup(event) {
    event.preventDefault();

    const token = document.getElementById("token").value;
    const newPassword = document.getElementById("new_password").value;
    const confirmPassword = document.getElementById("confirm_password").value;

    const response = await fetch(
        "/auth/super-admin/setup-password",
        {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                token,
                new_password: newPassword,
                confirm_password: confirmPassword
            })
        }
    );

    const result = await response.json();

    if (!result.success) {
        alert(result.message);
        return;
    }

    alert(result.data.message);
    window.location.href = "/admin/login";
}

const form = document.getElementById("superAdminSetupPasswordForm");

if (form) {
    form.addEventListener("submit", handleSuperAdminPasswordSetup);
}
