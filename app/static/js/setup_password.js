document.addEventListener("DOMContentLoaded", () => {

    const form = document.getElementById("setupPasswordForm");

    if (!form) {
        return;
    }

    form.addEventListener("submit", async (event) => {

        event.preventDefault();

        const token = document.getElementById("token").value.trim();

        const newPassword =
            document.getElementById("new_password").value.trim();

        const confirmPassword =
            document.getElementById("confirm_password").value.trim();

        // =========================================
        // Validation
        // =========================================

        if (!newPassword || !confirmPassword) {

            alert("Please fill all fields.");
            return;
        }

        if (newPassword.length < 6) {

            alert("Password must be at least 6 characters.");
            return;
        }

        if (newPassword !== confirmPassword) {

            alert("Passwords do not match.");
            return;
        }

        // =========================================
        // Dynamic Endpoint
        // =========================================

        let endpoint = "";

        if (USER_TYPE === "admin") {

            endpoint = "/admin/api/setup-password";

        } else if (USER_TYPE === "voter") {

            endpoint = "/voter/api/setup-password";

        } else {

            alert("Invalid user type.");
            return;
        }

        // =========================================
        // Submit Request
        // =========================================

        try {

            const response = await fetch(endpoint, {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    token: token,
                    password: newPassword
                })

            });

            const data = await response.json();

            if (!response.ok) {

                alert(data.message || "Failed to set password.");
                return;
            }

            alert(data.message || "Password set successfully.");

            // =========================================
            // Redirect
            // =========================================

            if (USER_TYPE === "admin") {

                window.location.href = "/admin/login";

            } else {

                window.location.href = "/voter/login";
            }

        } catch (error) {

            console.error("Setup Password Error:", error);

            alert("Something went wrong.");
        }

    });

});