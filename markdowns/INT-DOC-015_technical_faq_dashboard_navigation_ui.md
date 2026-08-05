intella Technical Doc · INT-DOC-015
intella — Internal Knowledge Base (training/simulation use) Page 1

# Technical Troubleshooting FAQ: Dashboard, Navigation & UI Issues
Common UI bugs, layout issues, and navigation problems reported by dashboard users

## How to Use This Document
Each entry describes a symptom, its likely cause, and resolution steps. These are almost entirely self-serve/cosmetic issues that don't touch billing, account authority, or data disclosure — no identity verification is required to walk a user through any of these.

---

### 1. Sidebar menu disappears when the browser window is resized smaller
**Symptom:** User reports the left navigation sidebar vanishes entirely on a smaller laptop screen or a resized window, with no way to get it back.
**Cause:** The dashboard's responsive layout collapses the sidebar into a hamburger menu below ~1024px width; users unfamiliar with the icon miss it.
**Resolution:** Point the user to the hamburger icon (☰) in the top-left corner at narrower widths — this expands the sidebar as an overlay. Recommend a minimum 1280px window width for the smoothest experience with the Agent Builder specifically.

### 2. Agent Builder canvas won't save changes — "Save" spins indefinitely
**Symptom:** User edits an agent's persona/flow in the visual Agent Builder, clicks Save, and the spinner never resolves.
**Cause:** Most commonly a validation error on an unconnected node or an empty required field somewhere in the flow that the UI fails to surface clearly, so the save request is silently rejected server-side.
**Resolution:** Ask the user to check for any node in the flow with a red/incomplete indicator (even off-screen) — scroll the full canvas. Refreshing the page and re-attempting a smaller, incremental save (one change at a time) often isolates which specific change is triggering the validation failure.

### 3. Dark mode causes unreadable white-on-white text in some panels
**Symptom:** After switching to dark mode, certain secondary panels (e.g. the Knowledge Base preview pane) show white text on a white background.
**Cause:** Known cosmetic issue in a subset of panels that haven't yet been fully re-themed for dark mode.
**Resolution:** Advise switching back to light mode as a workaround for the affected panel specifically. Log as a UI defect for the Product/Design team — this is a known, tracked issue, not something support can fix live.

### 4. Dashboard loads a blank white screen immediately after login
**Symptom:** User logs in successfully (redirect happens) but lands on a completely blank page instead of the dashboard home.
**Cause:** Most often a browser extension (ad blocker or script blocker) interfering with the dashboard's JavaScript bundle, or a corrupted local cache from a previous dashboard version.
**Resolution:** Ask the user to hard-refresh (Ctrl/Cmd+Shift+R) or try an incognito window with extensions disabled. If the incognito window loads fine, the issue is a browser extension conflict on their end.

intella Technical Doc · INT-DOC-015
intella — Internal Knowledge Base (training/simulation use) Page 2

### 5. Real-time call monitoring view freezes mid-call
**Symptom:** Supervisor watching a live call via the real-time monitoring view sees the transcript/waveform freeze while the call is clearly still ongoing (caller/agent still audible if listening in).
**Cause:** The monitoring view maintains its own WebSocket connection to the dashboard separate from the underlying Ziila call stream; this connection can silently drop without an on-screen error while the actual call continues unaffected.
**Resolution:** Reassure the user the underlying call itself is not affected — only the live monitoring view. Ask them to refresh the monitoring page to re-establish its connection; this does not interrupt the live call in progress.

### 6. Knowledge Base search bar returns irrelevant results
**Symptom:** User searches their agent's Knowledge Base for a specific term and gets unrelated documents back, or no results despite the term clearly appearing in an uploaded file.
**Cause:** Newly uploaded files can take up to 10-15 minutes to finish indexing for search after upload completes (separate from the "Processing" status covered in INT-DOC-014 #11, which refers to ingestion, not search-index readiness).
**Resolution:** If the file was uploaded recently, ask the user to wait ~15 minutes and retry. If the file has been present for longer than that and search still misses it, escalate as a genuine indexing issue.

### 7. Drag-and-drop reordering of escalation triggers doesn't persist after refresh
**Symptom:** User reorders the priority of escalation triggers (INT-DOC-003) via drag-and-drop, but the original order reappears after navigating away and back.
**Cause:** The reorder action updates the UI optimistically but the underlying save call can fail silently if it isn't followed by leaving enough time before navigating away.
**Resolution:** Ask the user to wait for the small "Saved" confirmation toast to appear after each reorder before navigating to another page. If the toast never appears at all, treat as a genuine save failure and escalate.

### 8. Notification badge count doesn't clear after the user has read all notifications
**Symptom:** Bell icon shows "3" unread notifications even after the user has opened and read all of them.
**Cause:** Cosmetic cache issue where the badge count is calculated client-side from a value that doesn't always refresh on the same cycle as the notification list itself.
**Resolution:** A hard refresh of the page typically clears it. Purely cosmetic — does not affect notification delivery or content, only the unread counter display.

intella Technical Doc · INT-DOC-015
intella — Internal Knowledge Base (training/simulation use) Page 3

### 9. Browser back button breaks the multi-step agent setup wizard
**Symptom:** User is partway through the "New Agent" setup wizard, clicks the browser's back button to revisit an earlier step, and the wizard state resets or shows an error.
**Cause:** The wizard manages its own internal step state rather than using browser history entries, so the browser back button is not a supported navigation method within it.
**Resolution:** Advise the user to use the wizard's own "Back" button/step indicator within the UI, not the browser's back button, to move between steps without losing progress.

### 10. Mobile browser view cuts off configuration panels
**Symptom:** User accessing the dashboard from a phone browser finds that agent configuration panels are cut off on the right side with no way to scroll to the rest.
**Cause:** The Agent Builder and several configuration-heavy screens are not currently optimized for mobile viewports — they're designed for desktop/tablet use.
**Resolution:** Advise switching to a desktop or tablet browser for configuration tasks specifically; read-only views (call history, basic analytics) are mobile-friendly, but building/editing agents is not currently supported well on phone screens. Log as product feedback if the customer needs this regularly.

### 11. Arabic-labeled dashboard sections show misaligned right-to-left (RTL) layout
**Symptom:** When the dashboard's display language is set to Arabic, some panels show text overlapping icons or elements in the wrong visual order.
**Cause:** A subset of newer dashboard panels haven't yet been fully adapted for RTL layout and default to LTR positioning while still displaying Arabic text, causing visual misalignment.
**Resolution:** Confirm which specific panel is affected and log it for the Product/Design team as a known RTL-support gap. As a workaround, switching the dashboard display language to English resolves the layout (though not the underlying language preference) for that session.

### 12. Filter dropdown on Ticket/Call history resets every time the page is refreshed
**Symptom:** User sets a filter (e.g. date range, agent name) on the call history view, refreshes the page for any reason, and the filter reverts to default instead of persisting.
**Cause:** Filter state is currently held only in-memory (browser session) rather than being saved to the URL or user preferences, so any full page reload clears it by design.
**Resolution:** Advise the user this is current expected behavior — filters do not currently persist across a manual refresh. If this is a frequent pain point, log as product feedback; in the meantime, bookmarking a pre-filtered URL is not currently supported since filters aren't URL-encoded.
