"""Seed data for the local classroom API (no external services needed)."""
def sample_tasks():
    return [
        {"id": 1, "title": "Review semantic HTML", "description": "Practice accessible page structure.", "priority": "Low", "done": True},
        {"id": 2, "title": "Practice CSS layouts", "description": "Build a responsive grid.", "priority": "Medium", "done": True},
        {"id": 3, "title": "Connect Streamlit to FastAPI", "description": "Test authenticated API calls.", "priority": "High", "done": False},
        {"id": 4, "title": "Review session state", "description": "Practice preserving values between reruns.", "priority": "Medium", "done": False},
        {"id": 5, "title": "Prepare project demo", "description": "Rehearse the five-minute walkthrough.", "priority": "High", "done": False},
    ]
