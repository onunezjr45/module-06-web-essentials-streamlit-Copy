"""Streamlit frontend for the Module 6 Study Task Dashboard."""
import os
import pandas as pd
import streamlit as st
import api_client as api
from assistant import mock_stream, openai_stream

st.set_page_config(page_title="Study Task Dashboard", page_icon="📚",
                   layout="wide", initial_sidebar_state="expanded")


def initialize_state():
    for key, value in {"token": None, "username": None, "messages": [],
                       "notice": "", "auth_notice": ""}.items():
        if key not in st.session_state:
            st.session_state[key] = value


def logout(expired=False):
    st.session_state.clear()
    if expired:
        st.session_state["auth_notice"] = "Your session expired. Please log in again."
    st.rerun()


def handle_error(error):
    if isinstance(error, api.UnauthorizedError):
        logout(expired=True)
    st.error(str(error))


def show_login():
    st.title("📚 Study Task Dashboard")
    st.write("Sign in to manage your study goals and get planning suggestions.")
    if st.session_state.auth_notice:
        st.warning(st.session_state.auth_notice)
    with st.form("login_form", clear_on_submit=True):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Log in", type="primary")
    if submitted:
        if not username.strip() or not password:
            st.warning("Enter both your username and password.")
            return
        try:
            with st.spinner("Signing in..."):
                token = api.login(username.strip(), password)
                profile = api.get_current_user(token)
            st.session_state.token = token
            st.session_state.username = profile["username"]
            st.session_state.auth_notice = ""
            st.rerun()
        except api.UnauthorizedError:
            st.error("Invalid username or password.")
        except api.APIError as error:
            st.error(str(error))
    st.caption("Local demo account: student / CodingTemple123")


def sidebar():
    with st.sidebar:
        st.header("Study dashboard")
        st.write(f"Signed in as **{st.session_state.username}**")
        if st.button("Log out", key="logout"):
            logout()
        st.divider()
        st.subheader("Task filters")
        status = st.selectbox("Status", ["All", "Pending", "Completed"])
        priority = st.selectbox("Priority", ["All", "High", "Medium", "Low"])
        st.button("Refresh data", help="Fetch the latest tasks from the API.")
        st.divider()
        st.subheader("Assistant settings")
        mode = st.radio("Response mode", ["Demo (no API key)", "OpenAI (optional)"])
        if st.button("Clear chat"):
            st.session_state.messages = []
        st.caption("Tasks are stored in memory by the local API.")
    return status, priority, mode


def dashboard(tasks, status, priority):
    total = len(tasks)
    completed = sum(t["done"] for t in tasks)
    pending = total - completed
    cols = st.columns(3)
    cols[0].metric("Total tasks", total)
    cols[1].metric("Completed", completed)
    cols[2].metric("Pending", pending)
    st.progress(completed / total if total else 0)
    st.caption(f"Completion rate: {completed / total:.0%}" if total else "Completion rate: 0%")

    left, right = st.columns([2, 1])
    with left:
        st.subheader("Task list")
        filtered = [t for t in tasks
                    if (status == "All" or (status == "Completed") == t["done"])
                    and (priority == "All" or t["priority"] == priority)]
        rows = [{"ID": t["id"], "Task": t["title"], "Description": t["description"],
                 "Priority": t["priority"], "Status": "Completed" if t["done"] else "Pending"}
                for t in filtered]
        st.caption(f"Showing {len(rows)} of {total} tasks")
        st.dataframe(pd.DataFrame(rows, columns=["ID", "Task", "Description", "Priority", "Status"]),
                     hide_index=True, use_container_width=True)
        if not rows:
            st.info("No tasks match these filters.")
    with right:
        st.subheader("Tasks by status")
        st.bar_chart(pd.DataFrame({"Status": ["Completed", "Pending"],
                                  "Tasks": [completed, pending]}), x="Status", y="Tasks")


def manage_tasks(tasks):
    st.subheader("Add a task")
    with st.form("add_task", clear_on_submit=True):
        title = st.text_input("Task title", max_chars=120)
        description = st.text_area("Description", max_chars=1000)
        priority = st.selectbox("Task priority", ["Medium", "High", "Low"])
        submitted = st.form_submit_button("Add task", type="primary")
    if submitted:
        if not title.strip():
            st.warning("Please enter a task title.")
        else:
            try:
                with st.spinner("Adding task..."):
                    api.create_task(st.session_state.token, title.strip(), description.strip(), priority)
                st.session_state.notice = "Task added successfully."
                st.rerun()
            except api.APIError as error:
                handle_error(error)
    st.divider()
    st.subheader("Update task status")
    if not tasks:
        st.info("Add a task to get started.")
        return
    by_id = {t["id"]: t for t in tasks}
    selected = st.selectbox("Choose a task", list(by_id),
                            format_func=lambda i: f"#{i} — {by_id[i]['title']} ({'Completed' if by_id[i]['done'] else 'Pending'})")
    task = by_id[selected]
    if st.button("Mark pending" if task["done"] else "Mark complete", key="update_task"):
        try:
            with st.spinner("Updating task..."):
                api.set_task_status(st.session_state.token, selected, not task["done"])
            st.session_state.notice = "Task status updated."
            st.rerun()
        except api.APIError as error:
            handle_error(error)


def configured_key():
    key = os.environ.get("OPENAI_API_KEY", "")
    if key:
        return key
    try:
        return st.secrets.get("OPENAI_API_KEY", "")
    except (FileNotFoundError, KeyError):
        return ""


def chat(tasks, mode):
    st.subheader("Study assistant")
    st.caption("Ask for a study plan, progress summary, or next task. The assistant uses current API data.")
    real_mode = mode == "OpenAI (optional)"
    key = ""
    model = "gpt-4o-mini"
    if real_mode:
        key = st.text_input("OpenAI API key (optional if configured)", type="password",
                            value="", key="openai_key") or configured_key()
        model = st.text_input("OpenAI model", value=os.environ.get("OPENAI_MODEL", model))
        st.info("OpenAI mode sends your task data and chat history to OpenAI and may incur API charges.")
    else:
        st.info("Demo mode streams rule-based suggestions using your real task data; no AI API key required.")
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    prompt = st.chat_input("Ask about your study tasks", disabled=real_mode and not bool(key and model.strip()))
    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.write(prompt)
        with st.chat_message("assistant"):
            try:
                with st.spinner("Thinking..."):
                    stream = (openai_stream(st.session_state.messages, tasks, key, model.strip())
                              if real_mode else mock_stream(prompt, tasks))
                    response = st.write_stream(stream)
                if not response:
                    raise ValueError("No response received.")
            except Exception:
                response = "Could not generate a response. Check your API key, model and connection, or switch to Demo mode."
                st.error(response)
        st.session_state.messages.append({"role": "assistant", "content": response})


def main():
    initialize_state()
    if st.session_state.token is None:
        show_login()
        return
    status, priority, mode = sidebar()
    st.title("📚 Study Task Dashboard")
    if st.session_state.notice:
        st.success(st.session_state.notice)
        st.session_state.notice = ""
    try:
        with st.spinner("Loading tasks from the API..."):
            tasks = api.get_tasks(st.session_state.token)
    except api.APIError as error:
        handle_error(error)
        st.stop()
    overview, tasks_tab, ai_tab = st.tabs(["Overview", "Manage tasks", "AI assistant"])
    with overview:
        dashboard(tasks, status, priority)
        with st.expander("About this dashboard"):
            st.write("Metrics and chart show all API tasks. Sidebar filters affect the table. Changes are reflected after refreshing.")
    with tasks_tab:
        manage_tasks(tasks)
    with ai_tab:
        chat(tasks, mode)


if __name__ == "__main__":
    main()
