"""Centralized HTTP requests for the authenticated demo API."""
import os
import requests

API_URL = os.environ.get("TASK_API_URL", "http://127.0.0.1:8000").rstrip("/")


class APIError(Exception):
    pass


class UnauthorizedError(APIError):
    pass


class ConnectionError(APIError):
    pass


def request(method, path, token=None, **kwargs):
    headers = {"Accept": "application/json"}
    if token is not None:
        headers["Authorization"] = f"Bearer {token}"
    try:
        response = requests.request(
            method, API_URL + path, headers=headers, timeout=10, **kwargs
        )
    except (requests.exceptions.ConnectionError, requests.exceptions.Timeout) as exc:
        raise ConnectionError("Cannot connect to the API. Is the backend running?") from exc
    except requests.RequestException as exc:
        raise APIError("The API request could not be completed.") from exc

    if response.status_code == 401:
        raise UnauthorizedError("Unauthorized")
    if not response.ok:
        raise APIError(f"API request failed (HTTP {response.status_code}).")
    try:
        return response.json()
    except ValueError as exc:
        raise APIError("The API returned an invalid response.") from exc


def login(username, password):
    # OAuth2PasswordRequestForm expects form data, not JSON.
    data = request("POST", "/auth/token", data={"username": username, "password": password})
    if not isinstance(data, dict) or not isinstance(data.get("access_token"), str) or not data["access_token"]:
        raise APIError("The login response did not contain a token.")
    return data["access_token"]


def get_current_user(token):
    data = request("GET", "/users/me", token=token)
    if not isinstance(data, dict) or not isinstance(data.get("username"), str):
        raise APIError("The API returned an invalid user profile.")
    return data


def get_tasks(token):
    data = request("GET", "/tasks", token=token)
    fields = {"id", "title", "description", "priority", "done"}
    if not isinstance(data, list) or any(not isinstance(t, dict) or not fields.issubset(t) for t in data):
        raise APIError("The API returned invalid task data.")
    return data


def create_task(token, title, description="", priority="Medium"):
    return request("POST", "/tasks", token=token,
                   json={"title": title, "description": description, "priority": priority})


def set_task_status(token, task_id, done):
    return request("PATCH", f"/tasks/{task_id}", token=token, json={"done": done})
