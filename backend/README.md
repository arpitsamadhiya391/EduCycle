# EduCycle backend (Flask + MySQL)

**Status: first backend slice. Written but NOT yet executed** (the build environment had no network, so Flask extensions, MySQL and pytest could not be installed). Run the tests first (step 6) and fix anything they reveal.

## Setup (Windows, PowerShell, from `EduCycle\backend`)
1. Install Python 3.11+ and MySQL Server 9.7.
2. `python -m venv venv; .\venv\Scripts\Activate.ps1; pip install -r requirements.txt`
3. In MySQL: `CREATE DATABASE educycle_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;` and create a user with rights on it.
4. `copy .env.example .env`, then fill in `SECRET_KEY`, `JWT_SECRET_KEY` (long random strings) and the `DB_*` values.
5. Create tables, an admin and demo data:
   `flask --app run init-db` then `flask --app run create-admin` then `flask --app run seed-demo`
   (Migrations: `flask --app run db init`, `db migrate -m "initial"`, `db upgrade` can replace `init-db`. Not pre-generated because they were not verified against MySQL 9.7.)
6. Tests (SQLite in memory, no MySQL needed): `python -m pytest tests -v`
7. Run: `python run.py`, then open http://127.0.0.1:5000/. Flask serves the existing frontend, so the `/api` base path works unchanged.

## Modes
The mode is stored in `platform_settings` and decided by the server. Every row has `is_demo`; every query filters by the current mode, so demo and live rows never mix. Demo users cannot act in Live Mode. Only role `admin` (read from the database, not the token) can call `PUT /api/admin/mode` (needs `confirm:true`) or `POST /api/admin/demo/reset` (deletes only `is_demo` rows). In Live Mode every write returns 503 until `LIVE_TRANSACTIONS_ENABLED=true` in `.env`. Set it only after the tests pass and you have verified MySQL and login.

## Endpoints
| Method | Path | Auth |
|---|---|---|
| GET | /api/mode | public |
| POST | /api/auth/register, /login | public |
| POST/GET/PUT | /api/auth/logout, /me | user |
| GET | /api/books (q, cat, type, cond, status, avail, loc, sort, page, per_page), /api/books/<id> | public |
| POST/PUT/DELETE | /api/books, /api/books/<id> | owner (delete blocked once borrowing history exists) |
| POST/GET | /api/borrow/requests (?box=incoming) | user |
| POST | /api/borrow/requests/<id>/accept, /reject | book owner |
| GET | /api/borrow/records (?role=lender) | user |
| POST | /api/borrow/records/<id>/return | lender |
| PUT/POST/GET | /api/admin/mode, /admin/demo/reset, /admin/stats | admin |

Errors are `{"error": "...", "fields": {"field": "message"}}`.

## More endpoints
| Method | Path | Who |
|---|---|---|
| POST/GET | /api/donations/requests (?box=incoming) | user |
| POST | /api/donations/requests/<id>/accept, /reject, /complete | donor |
| POST/GET | /api/donations/needs | user / public |
| GET | /api/donations/needs/<id>/matches (?mine=true) | user |
| POST | /api/donations/needs/<id>/offer (book_id), /confirm | donor / requester |
| GET/POST/DELETE | /api/wishlist, /api/wishlist/<book_id> | user |
| GET/POST | /api/notifications, /<id>/read, /read-all | user |
| GET | /api/dashboard (user), /api/impact (public) | |

## Community, trust and admin endpoints
| Method | Path | Who |
|---|---|---|
| GET/POST | /api/groups (?loc=), /api/groups/<id>, /join, /leave, /members | public / member |
| POST | /api/messages (to_user_id or group_id + body) | user |
| GET | /api/messages?with=<uid> or ?group_id=<id>, /api/messages/inbox | user |
| POST/GET | /api/reviews (kind borrow/donation, record_id, rating 1-5), /api/reviews/user/<id> | participants / public |
| GET | /api/users/<id>, /api/leaderboard (public), /api/ecopoints (user) | |
| POST | /api/reports (kind book/user) | user |
| GET/POST | /api/admin/reports, /admin/reports/<id>/resolve, /admin/users, /admin/users/<id>/suspend or /activate | admin |
| GET | /api/books/locations | public |

EcoPoints are calculated from existing records (lend 10, borrow and return 5, donate 20, receive 5, list 2, review 2); badges start at 10, 50, 100 and 200 points. The groups table is named `community_groups` because GROUPS is reserved in MySQL 8+.

## Not done yet
Frontend wiring: only `js/api.js` exists; the pages still use localStorage and are not connected to `/api`. Location discovery is by city/area text, not GPS distance. No login rate limiting. Tokens in sessionStorage are exposed to XSS; httpOnly cookies are stronger. Migrations are not pre-generated. **None of the backend has been run**: the build environment had no network, so it was only syntax-checked. Run the tests, then verify against MySQL 9.7.

## Troubleshooting
- `RuntimeError: Set SECRET_KEY...`: `.env` is missing or not in `backend/`.
- `cryptography package is required for sha256_password or caching_sha2_password`: `pip install cryptography`.
- `Access denied for user`: check `DB_USER`/`DB_PASSWORD`; special characters are handled for you.
- `Can't connect to MySQL server`: start the MySQL service; check `DB_HOST`/`DB_PORT`.
- 503 "Live Mode is read-only": intended. See Modes.
