EduCycle — Phase 2: MySQL-backed registration and login
=======================================================

This patch builds on the Phase 1 catalogue patch. It changes only:
- js/api.js
- js/auth.js
- js/main.js (footer wording only; no layout redesign)

What this phase connects:
- POST /api/auth/register
- POST /api/auth/login
- GET /api/auth/me (restore the signed-in user on page refresh)
- POST /api/auth/logout (revoke the token)
- JWT token is stored in sessionStorage for the browser session.
- The header's signed-in user now comes from the backend, not the old localStorage demo session.

Still NOT connected in this phase:
- Creating/updating/deleting book listings
- Borrowing and donation requests
- Wishlist, messages, notifications, profile updates and admin actions
- Email password reset
- The dashboard's transaction data (it may still show local demo data)

INSTALLATION
1. Stop Flask with Ctrl+C.
2. Extract this ZIP into the main EduCycle project folder — the folder containing index.html, js, css, and backend.
3. Allow replacement of js/api.js, js/auth.js and js/main.js.
4. Do not replace/delete backend/, backend/.env, or any database files.
5. Start Flask from the backend directory: python run.py
6. Open http://127.0.0.1:5000/ and press Ctrl+F5.
7. Open Sign up and create a test account. Use a valid email, password of at least 8 characters, select Student/Lender/Donor, and enter a city.
8. After successful registration, the server should create the account in MySQL and sign you in. Refresh the page; the account should remain signed in for the current browser session.
9. Log out, then log back in using the same email and password to verify authentication.

IMPORTANT
- Keep the server in Demo Mode for this test. The backend is configured to block normal live-mode writes until the administrator deliberately enables them.
- This patch authenticates accounts with Flask/MySQL, but it does not yet connect borrowing, lending, donation, or dashboard records to the backend.
- Do not use the sample demo user's password for personal accounts. Create your own test account.
- Never share your password, JWT token, or .env file.
