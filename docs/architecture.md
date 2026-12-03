# Architecture

## Moving pieces

I use one Django process to serve pages, handle forms, enforce permissions, and read and write the database. I render the interface with templates and small local CSS and JavaScript files; I do not send the full attendee dataset to the browser. I deployed Django on Render with Supabase PostgreSQL, and I use SQLite for local development. I configured a GitHub Actions workflow to request `manage.py expire_reservations` every five minutes, with its database and secret key supplied through repository secrets. I also expire overdue holds when the dashboard, registration pages, or booking flow need current data. The two manual workflow runs succeeded; I have not yet seen a scheduled run.

I split the app by responsibility: `accounts` handles email login and roles; `events` handles events, sessions, and staff assignments; `registrations` handles status changes, capacity, the timeline, CSV export, and expiry; `alerts` stores fill episodes; and `dashboard` aggregates the data each user can see. I put seat-changing operations in the registrations service module. Each operation runs in a database transaction: it locks the session row, expires stale reservations, and then writes the requested change, timeline entries, seat count, and alert state.

## Example request: reserve the last seat

1. A signed-in user submits the registration form with CSRF protection.
2. The view validates the name and email, then calls `reserve()`.
3. `reserve()` locks the session row, checks the organizer role or session assignment, rejects archived/deleted sessions, and expires stale holds.
4. It checks the per-session email uniqueness and seat counter, creates a Reserved registration and its creation timeline entry, increments occupied seats, and creates an alert if the session just filled.
5. The transaction commits and the browser redirects to the registration's detail page. A concurrent request waits on the row lock and rechecks capacity before it can reserve.

## Deliberate scope

I soft-delete sessions so their registrations and audit entries stay available. I left out public self-registration, QR codes, a waitlist, email notifications, and payments because they are stretch ideas beyond the ten required goals. Server-rendered pages let me deploy one app. The scheduled workflow is set up to expire reservations without web traffic, but GitHub may delay scheduled runs, and I still need to observe one. Request-time catch-up and manual expiry runs have been checked.
