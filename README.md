# FitLife AI Backend

FastAPI backend for the FitLife AI frontend.

## Run locally
1. Create a virtual environment and install dependencies:
   `python -m pip install -r requirements.txt`
2. Create `.env` from your own secure values (never commit it):
   - `SUPABASE_URL`
   - `SUPABASE_ANON_KEY`
   - `SUPABASE_SERVICE_ROLE_KEY`
   - `SUPABASE_JWT_SECRET` (if using legacy HS256 JWT signing)
   - `GROQ_API_KEY` or `OPENAI_API_KEY` for AI Coach
3. Start the API:
   `python -m uvicorn main:app --reload`
4. Open `http://127.0.0.1:8000/docs`.

## Supabase database
The project expects these existing tables: `profiles`, `user_goals`,
`user_preferences`, `water_logs`, and `weight_logs`.

Run `sql/new_tables.sql` in the Supabase SQL Editor to add optional features:
`nutrition_logs`, `workouts`, `workout_exercises`, and `coach_messages`.
Review the SQL and existing project schema before applying it.

## Important
- `.env`, `.venv`, and Python cache files are intentionally excluded.
- The service-role key must stay on the backend only. Never put it in Lovable
  frontend environment variables or commit it to source control.
- This archive contains backend source only, not the Lovable frontend.
- Python source files passed a syntax compilation check during review. Live
  Supabase/API integration still needs to be tested with your own credentials.
