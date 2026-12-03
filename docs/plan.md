# Plan and build record

I split the work into four stages. I built the data model, permissions, and seat transactions first because the rest of the app depends on them. I then added the screens, demo data, tests, and deployment.

| Stage | Estimated time | What happened |
|---|---|---|
| 1. Models, roles, events, and seat transactions | About 3 hours | I committed the foundation as `f55d6c5`. The migration check found missing URL modules; I added them and reran the migration. |
| 2. Registration, dashboard, and alert screens | About 3 hours | I committed the interface as `723b208`. A rendering test found that static files expected a manifest; I changed the storage setting and reran the tests. |
| 3. Demo data, expiry, and integrity checks | About 2 hours | I committed the demo seed and checks as `3129491`. Repeated seeding and SQLite tests passed. On 3 December, I ran the last-seat test against local PostgreSQL 16; it passed and cleaned up its test database. |
| 4. Review, documentation, and deployment | About 4 hours | I configured deployment in `39f1b49`, fixed the same-title dashboard count in `eccc325` and `e788e05`, and verified both roles on the live site. Two manual expiry workflow runs passed; a scheduled run remains unverified. |

The stage estimates add up to about 12 hours. Looking back, I estimate that I spent **about 11 hours**; I did not track each stage separately. I committed work at checkpoints, including `cc634cb` for deployment settings, `a09d79b` for moving the cron away from minute zero, and `49eb18e` for closing PostgreSQL connections in the concurrency test. The assistant could edit code but could not write to `.git` in this workspace, so I made the commits in my Terminal after each checkpoint. I left optional stretch features out to finish the ten required goals. I am keeping the final documentation commit for last.
