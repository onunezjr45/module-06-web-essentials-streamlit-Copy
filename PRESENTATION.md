# Five-minute presentation guide

## 0:00–2:00 — Live demo
- Start both servers before presenting and open the Streamlit app.
- "This is my Study Task Dashboard. It helps students manage study goals and
  get suggestions based on their task progress."
- Sign in as student. Show total, completed, pending, the task table and chart.
- Filter tasks by priority. Open Manage tasks and add "Practice API testing"
  with High priority. Mark the task complete and show the updated metrics.
- Open AI assistant, ask "Create a study plan", and show the streamed response.
  Explain that demo mode is rule-based and that a real OpenAI mode is optional.

## 2:00–3:00 — Architecture
"My Streamlit frontend sends HTTP requests through api_client.py to a FastAPI
backend. The login endpoint receives form data and returns a signed JWT.
Streamlit puts that token in session state and includes it in the Authorization
header on subsequent requests. FastAPI validates the token, reads or updates
in-memory task data, and returns JSON. The frontend converts that JSON into
a dataframe, metrics and a chart. Chat history also lives in session state."

## 3:00–4:00 — One challenge
"A key challenge in this design is Streamlit rerunning the script on widget
interactions. Session state allows the token and conversation to survive those
reruns. Centralizing API calls also lets the frontend handle network failures and
expired tokens consistently." Demonstrate a failure only if time permits.
Adapt this section to the challenge you personally encountered while testing.

## 4:00–5:00 — Improvements
"With another week, I would add persistent database storage, separate accounts
with secure password hashing, and automated UI tests. I would also add due
dates and more personalized study recommendations."
Finish by logging out and showing that the login form returns.
