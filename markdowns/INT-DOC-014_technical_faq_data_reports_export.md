intella Technical Doc · INT-DOC-014
intella — Internal Knowledge Base (training/simulation use) Page 1

# Technical Troubleshooting FAQ: Data, Reports & Export Issues
Common problems with exports, downloads, recordings, and analytics data

## How to Use This Document
Each entry describes a symptom, its likely cause, and resolution steps. None of these require identity verification on their own (they're read/export of the requester's own already-accessible data) — but if a request asks to export data belonging to *another* user or workspace, stop and apply INT-DOC-009 before proceeding.

---

### 1. "Export Reports" button is greyed out / does nothing when clicked
**Symptom:** User clicks Export on the Reports page and nothing happens — no download, no error.
**Cause:** Most often the selected date range has zero data (export is disabled rather than generating an empty file), or the user's role is Viewer/Agent Seat, which has read access but not export permission.
**Resolution:** Confirm the selected date range actually contains data by checking the on-screen chart/table first. Confirm the user's role — Viewer/Agent Seat roles can view but not export; a Developer, Billing Manager, Admin, or Owner role is required to export, depending on the report type.

### 2. CSV export cuts off after exactly 1,000 rows
**Symptom:** User expects thousands of call records in an export but the CSV stops at 1,000 rows.
**Cause:** Expected behavior — the in-dashboard "Quick Export" button caps at 1,000 rows to keep exports fast. This is a known, documented limit, not a bug.
**Resolution:** For larger exports, direct the user to `GET /v1/cx/interactions` with pagination (see INT-DOC-004), or the bulk export option under Scale/Enterprise (Dashboard → Reports → Bulk Export, which emails a download link once ready rather than generating inline).

### 3. Exported transcript file is empty or contains only whitespace
**Symptom:** User downloads a transcript export and the file opens but has no visible text.
**Cause:** Almost always a still-processing job — batch transcription jobs (INT-DOC-002) can take longer than the export UI's optimistic download trigger, especially for files near the 500MB/4-hour limit.
**Resolution:** Check the job status via `GET /v1/transcribe/{job_id}` — if status is not `completed`, the export was triggered prematurely. Ask the user to wait for completion and re-export, or query the job status endpoint directly if building a custom integration.

### 4. Call recording playback fails with "audio unavailable"
**Symptom:** User clicks to play back a call recording in the dashboard and gets an error instead of audio.
**Cause:** Two common causes: (a) the recording has passed its retention window per INT-DOC-010 and was auto-deleted, or (b) for Enterprise on-premise deployments, audio is never transmitted to intella's cloud at all, so cloud-dashboard playback will never work for those calls by design.
**Resolution:** Check the call date against the workspace's configured retention period (default 180 days). For on-premise deployments, confirm with the customer whether playback is expected to work from their own local storage instead — this is documented, not a defect.

intella Technical Doc · INT-DOC-014
intella — Internal Knowledge Base (training/simulation use) Page 2

### 5. intellaCX analytics dashboard shows "No data" for a date range with known calls
**Symptom:** User knows calls happened on a given day but the sentiment/churn dashboard shows nothing for that range.
**Cause:** Most commonly a timezone display mismatch — the dashboard defaults to the workspace's configured timezone, which may differ from the user's local browser timezone, shifting calls just outside the selected range.
**Resolution:** Check Dashboard → Settings → Timezone against the user's expectation. Widen the date range by a day on each side as a diagnostic step; if data appears, it confirms a timezone boundary issue rather than missing data.

### 6. Scheduled report email never arrives
**Symptom:** User configured a recurring weekly/monthly report email but has never received one.
**Cause:** Spam filtering (most common), or the scheduled report was configured but never actually saved/activated due to a UI issue where the "Save Schedule" step wasn't completed.
**Resolution:** Ask the user to check spam and allowlist `reports@intella.me`. Then confirm in Dashboard → Reports → Scheduled that the schedule shows as "Active" — if it shows "Draft," it was never actually saved and needs to be re-created.

### 7. Export includes timestamps in the wrong timezone
**Symptom:** Exported CSV shows call times that don't match what the user remembers, off by a fixed number of hours.
**Cause:** Raw API/export data is stored and returned in UTC by design; the dashboard UI converts to workspace timezone for display, but CSV/API exports do not perform this conversion automatically.
**Resolution:** Clarify that exports are UTC by design (documented behavior, not a bug) and provide the workspace's UTC offset so the user can convert, or recommend they build the conversion into their own reporting pipeline if this is a recurring need.

### 8. Bulk export of intellaMX subtitle files times out on large batches
**Symptom:** Customer requests bulk export of a full season's worth of SRT files and the job fails or times out.
**Cause:** Bulk batch export (Scale/Enterprise) has a soft limit around 50 files per batch request before backend queue timeouts become likely.
**Resolution:** Recommend splitting the export request into batches of 25-30 files. If the customer needs larger single-batch support regularly, flag to the CSM for a Solutions Engineering conversation about dedicated capacity.

### 9. Duplicate rows appear in an exported usage report
**Symptom:** Same call or usage record appears twice in an exported report.
**Cause:** Usually caused by a call that was re-processed after a mid-call reconnect (see INT-DOC-002 streaming session limits) — the underlying billing record is not duplicated, but the reporting view can show the original and resumed segment as two rows before final aggregation completes.
**Resolution:** Confirm actual billed minutes via `GET /v1/usage` (INT-DOC-002) rather than the row count in the report export — this endpoint reflects the deduplicated, final billed amount. If the discrepancy persists there too, escalate to technical support as a genuine billing data issue rather than a display artifact.

intella Technical Doc · INT-DOC-014
intella — Internal Knowledge Base (training/simulation use) Page 3

### 10. PDF invoice download returns a 404
**Symptom:** User clicks an invoice PDF link from Billing → Invoice History and gets a "not found" page.
**Cause:** Invoice PDF links are generated with a short-lived signed URL; if the user bookmarked or shared the link rather than clicking fresh from the dashboard, the link has likely expired.
**Resolution:** Ask the user to navigate to Billing → Invoice History and click the invoice again rather than using a saved link — this generates a fresh signed URL. If it still 404s from a fresh click, escalate as a genuine technical issue.

### 11. Knowledge Base file upload stuck at "Processing" indefinitely
**Symptom:** User uploads a PDF/DOCX to an agent's Knowledge Base (INT-DOC-003) and the status never moves past "Processing."
**Cause:** Most commonly an oversized or malformed file (e.g. a scanned PDF with no extractable text layer, or a file that exceeds the workspace's remaining storage quota silently queuing rather than erroring).
**Resolution:** Check current Knowledge Base storage usage against the plan's quota (INT-DOC-003 table). Confirm the PDF has an extractable text layer, not just scanned images. If both check out and it's still stuck after 30 minutes, escalate as a stuck processing job.

### 12. Webhook payload for call summaries never arrives at the customer's endpoint
**Symptom:** Customer configured a generic webhook (INT-DOC-003) but their system never receives call summary payloads.
**Cause:** Most commonly the customer's endpoint is behind auth or firewall rules that reject intella's outbound calls, or the webhook URL was saved with a typo and never actually validated.
**Resolution:** Ask the customer to check their endpoint's inbound logs for any rejected/failed requests from intella's IP range. Re-verify the webhook URL in Dashboard → Integrations → Webhooks, and use the "Send Test Payload" button to confirm end-to-end delivery before assuming it's an intella-side issue.
