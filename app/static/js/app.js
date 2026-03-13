/*
=============================================================================
ClaudeRocks — Client-Side JavaScript
=============================================================================

DECISION: Vanilla JavaScript (no framework)
We use plain JavaScript without any framework (React, Vue, jQuery).

WHY:
1. No build step required (no Webpack, Vite, etc.)
2. Works in all modern browsers without transpilation
3. The interactivity needs are minimal (polling, badge updates)
4. Educational — shows how things work without framework magic

WHAT THIS FILE DOES:
1. Polls for new notification counts every 30 seconds
2. Updates the notification badge in the navbar
3. That's it! All other interactivity comes from Bootstrap (modals,
   dropdowns, collapses) which works via data attributes in HTML.

ALTERNATIVES:
- HTMX: Send HTML fragments from server, no JavaScript needed for
  dynamic updates. Would replace this polling with hx-trigger="every 30s".
- Alpine.js: Lightweight reactivity (3KB). Good for simple interactions
  without the weight of React/Vue.
- React/Vue SPA: Full client-side rendering. Overkill for this app but
  standard for complex enterprise UIs.
=============================================================================
*/

(function () {
    "use strict";

    // =======================================================================
    // Notification Polling
    // =======================================================================
    //
    // DECISION: 30-Second Polling Interval
    // We check for new notifications every 30 seconds. This balances
    // responsiveness (users see new notifications within 30 seconds)
    // with server load (2 requests/minute per connected user).
    //
    // MATH: 100 concurrent users × 2 req/min = 200 requests/minute.
    // That's ~3.3 requests/second — trivial for any server.
    //
    // ALTERNATIVES:
    // - 5 seconds: More responsive but 12× more server load
    // - 60 seconds: Less load but users wait longer
    // - WebSocket: Instant but requires persistent connections
    // - SSE (Server-Sent Events): One persistent HTTP connection,
    //   server pushes when data changes. Best middle ground.
    //
    // IMPLEMENTATION NOTES:
    // - We only poll if the user is logged in (badge element exists)
    // - We use fetch() (modern) instead of XMLHttpRequest (legacy)
    // - Errors are silently caught (no annoying popups if network drops)

    const POLL_INTERVAL_MS = 30000; // 30 seconds
    const badge = document.getElementById("notif-badge");

    if (badge) {
        setInterval(async () => {
            try {
                const response = await fetch("/api/notifications/count");
                if (!response.ok) return;

                const data = await response.json();
                const count = data.count || 0;

                badge.textContent = count;
                if (count > 0) {
                    badge.classList.remove("d-none");
                } else {
                    badge.classList.add("d-none");
                }
            } catch {
                // Silently handle network errors.
                // DECISION: Silent failure for polling
                // If the server is unreachable, we don't show an error —
                // the user will naturally notice when they interact with
                // the page. An error banner on every failed poll would be
                // annoying and unhelpful.
            }
        }, POLL_INTERVAL_MS);
    }
})();
