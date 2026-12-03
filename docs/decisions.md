# Decisions

## 1. One Django application

- **I chose:** Server-rendered Django with small CSS and JavaScript files.
- **I ruled out:** A separate React frontend and REST backend.
- **Reason:** I could deploy one process and keep validation, permissions, and database transactions together within the time available.

## 2. PostgreSQL row lock for seat changes

- **I chose:** Lock the parent session row inside a transaction before changing occupied seats.
- **I ruled out:** Letting two requests count active registrations independently and trust the same count.
- **Reason:** Both requests for the last seat could otherwise see it as free. I ran the concurrency test against local PostgreSQL; it passed with only one reservation taking the last seat. SQLite is a local fallback and cannot test `SELECT FOR UPDATE`.

## 3. Preserve history on session deletion

- **I chose:** Mark sessions as deleted while keeping their registrations and audit entries.
- **I ruled out:** Cascade deletion in the database.
- **Reason:** I wanted to keep the attendee history when someone deletes a session.

## 4. Scheduled expiry with request catch-up

- **I chose:** A management command requested every five minutes by GitHub Actions, plus expiry during important reads and writes.
- **I ruled out:** Relying only on a continuously running worker.
- **Reason:** My free web service can sleep. The request path frees overdue holds when someone opens a relevant page or changes a booking. I offset the cron to minute 2 and every five minutes after that to avoid the top of the hour. Both manual runs passed; I still need to see a scheduled run.

## 5. Alert per fill episode

- **I chose:** A session `fill_cycle` and a new alert row each time it fills.
- **I ruled out:** One permanent `dismissed` flag on the session.
- **Reason:** I wanted dismissal to apply to the current full episode. If a seat opens and fills again, the next episode needs its own alert.

## 6. Static file storage, later reversed

- **I first chose:** Compressed manifest storage for hashed static asset URLs.
- **I changed to:** Compressed static storage without a manifest requirement.
- **Reason:** Rendering tests failed in a fresh checkout before the manifest had been built. I removed that local setup requirement; the production build still runs `collectstatic`.
