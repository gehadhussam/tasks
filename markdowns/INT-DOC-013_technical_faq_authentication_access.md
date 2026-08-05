intella Technical Doc · INT-DOC-013
intella — Internal Knowledge Base (training/simulation use) Page 1

# Technical Troubleshooting FAQ: Authentication & Access Issues
Common login, session, role, and API-key problems reported by dashboard and API users

## How to Use This Document
Each entry below describes a symptom a user might report, its likely cause, and the resolution steps to walk them through. These are common, self-serve-resolvable technical issues — most do not require identity verification (see INT-DOC-009) unless the resolution involves a role or billing change, which is called out explicitly where relevant.

---

### 1. "Invalid credentials" error despite entering the correct password
**Symptom:** User is confident their email/password are correct but the dashboard rejects login.
**Cause:** Most commonly a stale cached session cookie, or the user is attempting to log into the wrong regional login URL (e.g. using an old bookmarked link).
**Resolution:** Clear browser cookies for `dashboard.intella.me`, or try an incognito/private window. Confirm the user is on `https://dashboard.intella.me/login` and not a cached/bookmarked older URL. If it still fails, trigger a password reset rather than continuing to retry — repeated failed attempts risk account lockout (see #2).

### 2. Account locked out after multiple failed login attempts
**Symptom:** "Your account has been temporarily locked" message after 5 failed attempts.
**Cause:** Automatic lockout security control triggers after 5 consecutive failed password attempts within 15 minutes.
**Resolution:** Lockout auto-clears after 30 minutes, or the user can use the "Forgot Password" flow to reset immediately and clear the lock. This is not an identity-verification-gated action since it doesn't disclose account data or change billing/ownership.

### 3. SSO/SAML login stuck in a redirect loop
**Symptom:** Enterprise customer using SSO gets bounced between their identity provider and intella's login page repeatedly without completing login.
**Cause:** Almost always a clock-skew or misconfigured Assertion Consumer Service (ACS) URL on the customer's IdP side, or an expired SAML certificate.
**Resolution:** Ask the customer's IT admin to verify the ACS URL matches exactly what's shown in Dashboard → Settings → SSO Configuration, and check certificate expiry. If the certificate expired, a new one must be uploaded by an Admin. This is a Scale/Enterprise-only feature.

### 4. Password reset email never arrives
**Symptom:** User requests a password reset but no email shows up, even after several minutes.
**Cause:** Most often spam/junk filtering, or the user is checking an email address that isn't actually registered on the workspace.
**Resolution:** Ask the user to check spam/junk and to confirm the exact email address they're expecting the reset at. Reset emails are sent from `no-reply@intella.me` — ask them to allowlist this sender. If the address genuinely isn't registered, support can confirm only whether *an* account exists for that email pattern without disclosing further detail, per INT-DOC-009's data-sharing restriction.

intella Technical Doc · INT-DOC-013
intella — Internal Knowledge Base (training/simulation use) Page 2

### 5. Two-factor authentication (2FA) code rejected as invalid
**Symptom:** User enters the 6-digit code from their authenticator app but it's rejected every time.
**Cause:** Device clock drift on the user's phone is the most common cause — TOTP codes are time-based and a drift of more than ~30 seconds causes mismatches.
**Resolution:** Ask the user to check that their phone's date/time is set to automatic (not manual). If it still fails, an Admin can reset 2FA enrollment for that user from Dashboard → Team → [user] → Reset 2FA, after which the user re-enrolls.

### 6. Session expires too quickly / repeated "session timed out" errors
**Symptom:** User is logged out every few minutes even during active use.
**Cause:** Default session length is 8 hours of inactivity, so rapid timeouts usually indicate a browser extension clearing cookies, or the workspace has a custom shorter session policy set (Enterprise-only setting).
**Resolution:** Ask the user to check for aggressive privacy/cookie-clearing browser extensions. For Enterprise workspaces, confirm with an Admin whether a custom session-length policy is intentionally configured under Settings → Security.

### 7. API returns `VX-4010: Invalid or missing API key` despite the key looking correct
**Symptom:** Developer gets a 401 error on `/v1/transcribe` even though they copied the key from the dashboard.
**Cause:** Overwhelmingly common cause: the key was copied with a trailing space/newline, or a sandbox (`sk_test_`) key is being used against an endpoint/flow expecting production billing (which still authenticates, but the developer may be confusing this with a different error).
**Resolution:** Ask the developer to regenerate the key and copy it directly into an environment variable (not via a text editor that may add whitespace). Confirm they're using the correct key prefix (`sk_test_` vs `sk_live_`) for their intended environment. See INT-DOC-002 for full authentication details.

### 8. Sandbox key accidentally used in production, calls appear to silently fail
**Symptom:** Developer's production integration stops receiving expected billed usage / results look inconsistent.
**Cause:** Sandbox (`sk_test_`) keys are rate-limited more strictly and do not count toward production quota — under load they may throttle far sooner than a `sk_live_` key would, which reads as "silent failure" rather than an explicit rejection.
**Resolution:** Confirm which key prefix is in use in the production environment variable. Swap to the correct `sk_live_` key. See INT-DOC-002, "What's the difference between sandbox and production keys."

intella Technical Doc · INT-DOC-013
intella — Internal Knowledge Base (training/simulation use) Page 3

### 9. New team member invited but the invite link doesn't work
**Symptom:** Admin invites a colleague; colleague clicks the emailed link and gets "This invitation is no longer valid."
**Cause:** Invite links expire after 7 days, or the link was already used once (each invite link is single-use).
**Resolution:** An Admin can resend the invite from Dashboard → Team → Pending Invites → Resend. If the original invite is more than 7 days old, resending generates a fresh link automatically.

### 10. Admin can't see the Billing tab despite having the correct role
**Symptom:** User confirmed as Admin reports the Billing section is missing from their sidebar.
**Cause:** Per INT-DOC-009, Admin can manage plan/cancellation but **Billing Manager** is the role with full invoice/payment-method visibility — Admin has a narrower billing view by design (plan changes only, not payment method details). This is often mistaken for a bug.
**Resolution:** Clarify the role distinction per INT-DOC-009. If the user genuinely needs full billing visibility, an existing Owner/Admin can grant them the Billing Manager role in addition to their current role.

### 11. "Access Denied" appears on dashboard sections after a plan downgrade
**Symptom:** User previously had access to a feature (e.g. custom vocabulary upload, CCaaS integrations) and now sees "Access Denied."
**Cause:** Expected behavior — some features are plan-gated (e.g. CCaaS integrations are Scale/Enterprise only per INT-DOC-004). A downgrade removes access to tier-gated features immediately.
**Resolution:** Confirm the current plan tier against the feature's minimum tier requirement in the relevant technical doc (e.g. INT-DOC-004 for CCaaS, INT-DOC-006 for general plan features). Not a bug — explain the tier requirement and, if desired, route to Billing for an upgrade conversation.

### 12. Multiple browser tabs logged into different accounts cause session conflicts
**Symptom:** User has two intella accounts (e.g. personal trial + company workspace) open in separate tabs, and actions in one tab appear to affect the other, or logging out of one logs out both.
**Cause:** Session cookies are shared at the domain level by default in most browsers, so multiple tabs on `dashboard.intella.me` can cross-contaminate sessions unless using separate browser profiles.
**Resolution:** Recommend using separate browser profiles or one account in a regular window and the other in an incognito/private window. This is a browser behavior, not an intella-side bug.
