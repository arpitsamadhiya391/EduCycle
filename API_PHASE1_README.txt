EduCycle Frontend API Integration — Phase 1
===========================================

This patch connects the public book catalogue and Home impact figures to the existing Flask API. It preserves the existing HTML/CSS design.

What this phase connects:
- GET /api/mode
- GET /api/books?per_page=50
- GET /api/impact
- Home and Explore book cards read from the API response.

Not connected in this phase:
- Registration and login
- Creating/editing/deleting book listings
- Borrowing and donation requests
- Wishlist, notifications, profile and admin actions
These still use the original frontend demo/localStorage code. Do not treat those actions as persistent server transactions yet.

Install on the existing combined EduCycle project:
1. Stop Flask with Ctrl+C in the terminal.
2. Extract this ZIP into the existing project root folder (the folder that contains index.html and the backend folder).
3. Allow Windows to replace the included files when prompted.
4. Do NOT delete or replace your backend folder, backend/.env, or backend/venv. This patch does not contain them.
5. Start Flask again from the backend folder with: python run.py
6. Open http://127.0.0.1:5000/ and press Ctrl+F5.
7. Open F12 > Network > Fetch/XHR. You should see /api/mode, /api/books?per_page=50, and /api/impact.

The server must be serving the frontend from the same Flask origin (as in your current setup). If you are serving the frontend from a separate Live Server port, use the Flask URL instead.
