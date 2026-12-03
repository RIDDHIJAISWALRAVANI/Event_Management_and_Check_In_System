# Submission

I built the ten required features and deployed the app. I have included the links, demo accounts, and the checks I completed below.

## Links

- **GitHub repository:** https://github.com/RIDDHIJAISWALRAVANI/Event_Management_and_Check_In_System
- **Live application:** https://event-management-checkin.onrender.com/

## Notes for the reviewer

I host the Django app on Render Free and use Supabase PostgreSQL. The first page load can be slow after the free web service has been idle.

I signed in to the live app as both demo users. With the staff account, I opened the dashboard, assigned sessions, an event, and the registration list. With the organizer account, I opened the dashboard, the new event form, registrations, and alerts. I could see the seeded data in both accounts.

On 3 December 2026, I ran **Expire reservations** twice from GitHub Actions. Both manual runs succeeded on `main`. When I refreshed the workflow page, it showed those two runs and no run with the `schedule` event yet. I ran the last-seat concurrency test against a local PostgreSQL 16 container: one request got the final seat, the other was rejected, and the test database cleaned up successfully. I also ran the SQLite suite: 10 tests passed and the PostgreSQL-only test was skipped. Django's system and migration checks passed.

## Demo credentials

I created these accounts with `seed_demo` and changed their passwords after the initial setup. These are the current demo-only credentials I am providing for review.

| Role | Email | Password |
|------|-------|----------|
| Organizer | organizer@demo.example | DEMO_ORG37gdh48!@d |
| Check-in staff | staff@demo.example | DEMO_STFybjy&$et45 |

## Stack

| Layer | What I used | Why I chose it |
|-------|---------------|-----|
| Frontend | Django templates, CSS, small JavaScript chart | I could deploy the pages with the backend |
| Backend | Django | I used its forms, authentication, transactions, and ORM |
| Database | Supabase PostgreSQL in production; SQLite locally | I needed PostgreSQL row locks for last-seat booking |
| Hosting | Render Free and Supabase Free | I could host the app and database publicly |

## Goal checklist

I implemented all ten goals. I checked the features locally and verified the live pages described above. The scheduled expiry trigger still needs its own successful run.

| # | Goal | Status | Notes |
|---|------|--------|-------|
| 1 | Accounts and roles | Implemented; live login checked | I signed in as both roles and checked the server-side permissions |
| 2 | Events | Implemented locally | I added create, edit, archive, and restore |
| 3 | Sessions | Implemented locally | I added create, edit, soft-delete, and capacity settings |
| 4 | Registration lifecycle | Implemented; scheduled run unverified | I tested transitions, manual expiry, and the PostgreSQL last-seat case |
| 5 | Staff assignments | Implemented; live list checked | I can assign staff to sessions; I opened the staff account's assigned-session list |
| 6 | Registration search | Implemented locally | I added server-side search, filters, sorting, pagination, and a result count |
| 7 | CSV import/export | Implemented locally | I added a per-row import report and a sheet with all registration statuses |
| 8 | Dashboard | Implemented locally | I added headline counts, breakdowns, and a 14-day check-in chart |
| 9 | Immutable history | Implemented locally | I added creation, status, and note entries, with database triggers preventing edits |
| 10 | Capacity alerts | Implemented locally | I added a badge, dismissal, and a new alert after a session fills again |

## Time spent

I estimate **about 11 hours** in total. I did not keep a timer or a per-session time log.

## Before I submit

1. I need to confirm that the two passwords above still sign in to the live app. I have already opened the live pages as both roles.
2. I need to check GitHub Actions for an **Expire reservations** run with event `schedule`. I have confirmed two successful manual runs. I keep `DATABASE_URL` and `SECRET_KEY` in repository secrets.
3. I need to push the remaining code commit, then commit and push this submission and the five required `docs/` files. I will check the public repository for the final versions.

## With another 12 hours

I would improve keyboard and mobile usability, add deeper tests for event editing, permissions, pagination, and CSV edge cases, and profile search with more data. I would also use a dedicated job runner if I needed more predictable expiry timing.

## What I would improve

I am least happy with the timing of automatic expiry. GitHub's five-minute schedule can be late or miss a run, and I have not yet seen a scheduled run in this repository. The app also expires old holds when people book or open key pages, so a stale hold will not block the next booking. The `occupied_count` field makes seat checks cheap, but it depends on every seat change going through the service functions. I would add monitoring for both assumptions in a larger deployment.
