class TriageSession:
    """Base class for a triage session."""
    def __init__(self, user_id):
        self.user_id = user_id
        self.state = {}
        self.finished = False

    def handle_message(self, message):
        """Process a user message and return bot reply."""
        raise NotImplementedError

    def generate_report(self):
        """Generate a summary report for JIRA."""
        return "No report available."

class TriageManager:
    """Manages triage sessions for users."""
    def __init__(self):
        self.sessions = {}

    def get_session(self, user_id, topic):
        key = (user_id, topic)
        return self.sessions.get(key)

    def start_session(self, user_id, topic, handler_cls):
        key = (user_id, topic)
        session = handler_cls(user_id)
        self.sessions[key] = session
        return session

    def end_session(self, user_id, topic):
        key = (user_id, topic)
        if key in self.sessions:
            del self.sessions[key]
