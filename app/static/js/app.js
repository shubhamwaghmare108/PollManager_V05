// =====================================
// Shared Browser Helpers
// =====================================

const PollManager = {

    getToken(role) {
        return localStorage.getItem(`${role}_token`);
    },

    getCookie(name) {
        const cookie = document.cookie
            .split("; ")
            .find(entry => entry.startsWith(`${name}=`));

        return cookie
            ? decodeURIComponent(cookie.split("=")[1])
            : null;
    },

    getRole(role) {
        return (
            localStorage.getItem(`${role}_role`) ||
            this.getCookie(`${role}_role`) ||
            null
        );
    },

    hasSession(role) {
        return !!(
            this.getToken(role) ||
            this.getRole(role)
        );
    },

    authHeaders(role) {
        const token = this.getToken(role);
        return token ? { "Authorization": `Bearer ${token}` } : {};
    },

    jsonHeaders(role) {
        return {
            ...this.authHeaders(role),
            "Content-Type": "application/json"
        };
    },

    logout(role, target) {
        fetch(
            "/auth/logout",
            {
                method: "POST",
                credentials: "same-origin"
            }
        ).finally(() => {
            localStorage.removeItem(`${role}_token`);
            localStorage.removeItem(`${role}_role`);
            window.location.href = target;
        });
    },

    // ✅ FIXED: Handles multiple URL patterns
    pollIdFromPath() {
        const parts = window.location.pathname.split("/").filter(Boolean);
        
        // URL patterns that contain poll IDs:
        // /admin/polls-page/1
        // /admin/api/polls/1
        // /voter/polls/1/vote
        // /admin/polls/1/parties
        
        const patterns = ["polls-page", "polls", "poll"];
        
        for (const pattern of patterns) {
            const index = parts.indexOf(pattern);
            if (index !== -1) {
                const pollId = parts[index + 1];
                // Validate it's a number
                if (pollId && /^\d+$/.test(pollId)) {
                    return pollId;
                }
            }
        }
        
        console.warn("Could not extract poll ID from URL:", window.location.pathname);
        return null;
    },

    lastPathSegment() {
        const parts = window.location.pathname.split("/").filter(Boolean);
        return parts[parts.length - 1] || null;
    },

    escapeHtml(value) {
        return String(value || "")
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;")
            .replace(/'/g, "&#039;");
    },

    redirectIfMissingToken(role, target) {
        if (!this.getToken(role)) {
            window.location.href = target;
            return true;
        }
        return false;
    }
};

// =====================================
// Confirm Actions
// =====================================

function confirmAction(message) {
    return confirm(message);
}

function confirmStartPoll() {
    return confirmAction("Are you sure you want to start this poll?");
}

function confirmStopPoll() {
    return confirmAction("Are you sure you want to stop this poll?");
}

function confirmDeclareResult() {
    return confirmAction("Declare poll result?");
}

function confirmVote() {
    return confirmAction("Are you sure you want to cast your vote?");
}

// =====================================
// Auto Close Alerts
// =====================================

setTimeout(() => {
    const alerts = document.querySelectorAll(".alert");
    alerts.forEach(alert => {
        const bsAlert = new bootstrap.Alert(alert);
        bsAlert.close();
    });
}, 3000);