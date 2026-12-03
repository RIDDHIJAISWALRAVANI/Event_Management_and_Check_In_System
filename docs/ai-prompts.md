# AI prompts and review

I used ChatGPT to help structure the project, draft parts of the implementation, and troubleshoot issues. I checked its output by running migrations and tests, reviewing the code, and trying both roles in the live app. I configured Supabase, Render, and GitHub Actions and made the Git commits from my Terminal. Below are the main project prompts in order; I combined related follow-ups and left out short status replies and screenshots.

## Understanding and building

1. “Analyze this files in the project” and “give me the whole file and folder structure” — I checked the assignment and the starting repository.
2. “i have changed decision to decisions” — I corrected the filename to `docs/decisions.md`.
3. “Now plan the whole file structure of the project to be build which should satisfy all the 10 requirements” — I mapped the files to the ten goals.
4. “Now following your file structure build out the whole project which at end should satisfy all the 10 requirements keep doing git commit in between at meaning full intervals” — I requested implementation drafts in stages.
5. “okay then as you complete a meaningful part of the work stop and tell me I will commit it then you can move further” — I took over the commits because the workspace could not write to `.git`.

## Deployment and review

6. “I need to create accounts” and “tell me the next steps I will do” — I used guidance while setting up Supabase and Render.
7. “okay now check the folder is anything left in docs or somewhere else that needs work/” and “Finish this” — the review found a dashboard count bug for two sessions with the same title. I got it fixed and checked the regression test.
8. “now check once again with the 10 tasks to be completed is anything left?” and “complete all the docs take estimated time 11 hours and complete everything” — I reviewed the ten goals and prepared the submission documents.
9. “GitHub Actions shows 0 expiry workflow runs how can I complete this?”, “but I have not schedule anything”, and “nothing” — I set up the Actions secrets, ran the expiry workflow manually, and checked its schedule. The manual runs passed; I have not seen a scheduled run.
10. “remove all docs I will commit them at very last” — I kept the documentation out of the code commits.
11. “PostgreSQL last-seat test. how to do this?” and “should i run the script here?” — I ran the concurrency test with local PostgreSQL 16. After fixing open worker connections, it passed and cleaned up the test database.
12. “its still not working” — I checked the workflow again; `main` was the default branch and the workflow was enabled, but there was still no scheduled run in the screenshot.

## Output I corrected

- The first model draft referenced `dashboard.urls` before that module existed. `makemigrations` failed; I added the missing URL modules and reran it.
- Manifest-based static storage failed view tests in a fresh checkout because no manifest existed. I changed to compressed static storage and reran the tests.
- The first dashboard grouping merged sessions that shared a title. I changed it to group by session ID and added a regression test.
- The PostgreSQL last-seat test initially passed its assertion but could not drop the test database because worker connections stayed open. I closed those connections and reran the test successfully, including teardown.

I also signed in to the hosted app as both demo roles and checked their pages. The unverified scheduled run and current demo passwords are still listed as outstanding in `SUBMISSION.md`.
