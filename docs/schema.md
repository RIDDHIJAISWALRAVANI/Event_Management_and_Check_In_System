# Schema

## Application tables

I have listed the tables in the PostgreSQL deployment below. IDs use `bigint`; strings use `varchar(n)` or `text`; dates use `date`; flags use `boolean`; Django `PositiveIntegerField` uses `integer` with a nonnegative check; and timezone-aware timestamps use `timestamptz`. Foreign key (`FK`) columns use `bigint` and Django indexes them unless noted. `PK` and `unique` mean database constraints. Blank-capable strings use empty strings instead of null.

| Table | Columns and types | Relationships |
|---|---|---|
| `accounts_user` | `id` bigint PK; `password` varchar(128); `last_login` timestamptz nullable; `is_superuser` boolean; `first_name` varchar(150); `last_name` varchar(150); `email` varchar(254) unique; `is_staff` boolean; `is_active` boolean; `date_joined` timestamptz; `role` varchar(16) | One user to many assignments and timeline entries; many-to-many to groups and permissions via join tables |
| `events_event` | `id` bigint PK; `name` varchar(180); `description` text; `start_date`, `end_date` date; `venue` varchar(200); `archived` boolean | One event to many sessions |
| `events_session` | `id` bigint PK; `event_id` bigint FK; `title` varchar(180); `starts_at` timestamptz; `duration_minutes`, `capacity`, `occupied_count`, `fill_cycle` nonnegative integers; `location` varchar(180); `deleted` boolean | One event to many sessions; one session to many registrations and alerts |
| `events_sessionassignment` | `id` bigint PK; `session_id`, `user_id` bigint FKs | User and session are many-to-many through assignments |
| `registrations_registration` | `id` bigint PK; `session_id` bigint FK; `attendee_name` varchar(180); `attendee_email` varchar(254); `status` varchar(16); `reserved_at`, `status_changed_at` timestamptz | One session to many registrations; one registration to many timeline entries |
| `registrations_timelineentry` | `id` bigint PK; `registration_id` bigint FK; `kind` varchar(10); `old_status`, `new_status` varchar(16); `note` text; `actor_id` bigint FK nullable; `occurred_at` timestamptz | One registration to many entries; one user can author many entries; null actor means system expiry |
| `alerts_capacityalert` | `id` bigint PK; `session_id` bigint FK; `cycle` nonnegative integer; `dismissed` boolean; `created_at` timestamptz | One session to many fill episodes |

## Django framework tables

I enabled Django's auth, contenttypes, admin, and sessions apps, which create the following tables. My custom user model uses `accounts_user` instead of `auth_user`. I calculate the dashboard from the other tables, so it has no table of its own.

| Table | Columns and types | Relationships |
|---|---|---|
| `accounts_user_groups` | `id` bigint PK; `user_id` bigint FK; `group_id` bigint FK; unique `(user_id, group_id)` | User/group many-to-many |
| `accounts_user_user_permissions` | `id` bigint PK; `user_id` bigint FK; `permission_id` bigint FK; unique `(user_id, permission_id)` | User/permission many-to-many |
| `auth_group` | `id` bigint PK; `name` varchar(150) unique | One group to many group-permission rows |
| `auth_group_permissions` | `id` bigint PK; `group_id` bigint FK; `permission_id` bigint FK; unique `(group_id, permission_id)` | Group/permission many-to-many |
| `auth_permission` | `id` bigint PK; `name` varchar(255); `content_type_id` bigint FK; `codename` varchar(100); unique `(content_type_id, codename)` | One content type to many permissions |
| `django_content_type` | `id` bigint PK; `app_label` varchar(100); `model` varchar(100); unique `(app_label, model)` | One content type to many permissions and admin entries |
| `django_admin_log` | `id` bigint PK; `action_time` timestamptz; `object_id` text nullable; `object_repr` varchar(200); `action_flag` smallint nonnegative; `change_message` text; `content_type_id` bigint FK nullable; `user_id` bigint FK | One user to many admin entries |
| `django_session` | `session_key` varchar(40) PK; `session_data` text; `expire_date` timestamptz indexed | Django login sessions |
| `django_migrations` | `id` bigint PK; `app` varchar(255); `name` varchar(255); `applied` timestamptz | Migration bookkeeping |

## Constraints and invariants

I enforce unique user emails, unique `(session_id, attendee_email)` registrations, unique `(session_id, user_id)` assignments, unique `(session_id, cycle)` alerts, capacity >= 1, and `occupied_count <= capacity` in the database. Foreign keys protect the parents of registrations and timeline entries from hard deletion. Triggers reject timeline UPDATE and DELETE on PostgreSQL and SQLite. In the app, I validate event date order, allowed status changes, staff assignment, and capacity inside a transaction that locks the session row. The assignment form checks the user's role; direct database changes could bypass that form check.

I store `occupied_count` and `fill_cycle` on the session to make capacity checks and alert creation quick. This means every booking, cancellation, expiry, and capacity edit must go through the service methods. If the dataset grew 100 times, I would profile the name/email search and dashboard grouping first, then add indexes, search improvements, or precomputed totals where the measurements show a need.
