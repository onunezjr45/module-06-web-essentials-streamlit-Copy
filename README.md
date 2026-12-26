# Study Task Dashboard — Coding Temple Module 6

A Streamlit frontend connected to a local FastAPI backend with JWT authentication,
live task management, metrics, a chart, filters, and a streaming study assistant.

## Run on Windows (VS Code / PowerShell)

1. Download the ZIP and use **Extract All**. In VS Code select **File > Open Folder**
   and choose the extracted directory containing `backend.py` and `app.py`.
2. Open a terminal in VS Code. Confirm that `dir` lists both files.
3. Install the dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

4. Start the backend in terminal 1 and leave it running:

   ```powershell
   python -m uvicorn backend:app --reload
   ```

   API documentation: http://127.0.0.1:8000/docs

5. Open a **second terminal** (the + button in VS Code). From the same project folder:

   ```powershell
   python -m streamlit run app.py
   ```

6. Open http://localhost:8501 and sign in:

   - Username: `student`
   - Password: `CodingTemple123`

If a previous project is running on port 8000 or 8501, stop it first with Ctrl+C
in its terminal. Keep both project servers open while using the dashboard.

## Features and rubric

| Category | Implementation |
| --- | --- |
| Authentication | OAuth2 form login, signed JWT, profile endpoint, session-state token and logout |
| Dashboard | Three metric cards, live API dataframe, completion progress and bar chart |
| Data interaction | Add task form (POST), mark complete or pending (PATCH) |
| AI feature | Streaming chat with session history and current task context; demo mode or optional OpenAI |
| Layout and UX | Wide layout, sidebar filters and settings, three tabs, expander, spinners, connection errors and 401 handling |
| Code quality | Centralized HTTP client, session-state initialization, modular functions, dependency list |

## AI assistant

Demo mode works without an API key. Its transparent, rule-based responses use the
current task priorities and statuses; it is not a real LLM. Try "What should I do
next?", "Create a study plan", or "Summarize my progress".

For real AI responses, select OpenAI mode. Enter your own API key in the masked
field, set the OPENAI_API_KEY environment variable, or copy
`.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and fill in the key.
Select a model available to your account. OpenAI mode sends your task data and
conversation history to OpenAI and may incur charges. Never submit a real key.

## Architecture and API contract

Browser → Streamlit app.py → api_client.py → FastAPI backend.py → in-memory tasks.
The assistant uses the latest fetched tasks as read-only context. Streamlit
stores the JWT and chat messages in session state, not in a source file.

| Method / path | Input | Output |
| --- | --- | --- |
| POST /auth/token | Form username and password | access_token, token_type |
| GET /users/me | Bearer token | username |
| GET /tasks | Bearer token | Array of tasks |
| POST /tasks | Bearer token + JSON title, description, priority | New task (201) |
| PATCH /tasks/{id} | Bearer token + JSON done (boolean) | Updated task |

All task requests use the authorization header. Invalid or expired JWTs return
401 and Streamlit clears the session and shows login again. Tasks start with the
sample data in mock_data.py and reset when the API restarts. This is a local
single-account classroom demo, not production authentication or persistent storage.
The JWT signing key is random by default and tokens expire after 30 minutes.

## Manual acceptance checklist

- Try an incorrect password, then sign in using the demo credentials.
- Confirm all 5 seed tasks appear, with 2 completed and 3 pending.
- Change sidebar filters; verify the visible table changes.
- Add a new high-priority task; confirm the total increases.
- Mark it complete, then pending; check the counts and chart.
- Ask the Demo assistant for a study plan, then a progress summary; verify chat history.
- Clear chat and log out.
- Stop the backend while logged in, refresh the frontend, and verify the error message.
  Restarting the backend invalidates the previous token (unless a fixed secret was
  configured), so log in again when prompted.

## Submission

Submit the original project ZIP to Coding Temple if the assessment accepts ZIP
uploads. If it requests a repository link, upload these extracted files to your
own repository and submit that link. Keep secrets and virtual environments out
of the submission. See PRESENTATION.md for the five-minute walkthrough.
