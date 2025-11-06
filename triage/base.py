import threading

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
        self.active_user = None  # Track which user has an active session
        self.lock = threading.Lock()  # Lock to prevent concurrent session starts

    def get_session(self, user_id, topic):
        key = (user_id, topic)
        return self.sessions.get(key)

    def has_active_session(self):
        """Check if any user has an active session"""
        return self.active_user is not None

    def get_active_user(self):
        """Get the user ID of the active session"""
        return self.active_user

    def start_session(self, user_id, topic, handler_cls):
        """Start a new session. Returns (success, session_or_active_user).
        If successful: (True, session)
        If another user is active: (False, active_user_id)"""
        with self.lock:
            # Check if another user already has an active session
            if self.active_user is not None and self.active_user != user_id:
                return (False, self.active_user)
            
            # Start the session
            key = (user_id, topic)
            session = handler_cls(user_id)
            self.sessions[key] = session
            self.active_user = user_id
            return (True, session)

    def end_session(self, user_id, topic):
        key = (user_id, topic)
        if key in self.sessions:
            del self.sessions[key]
            self.active_user = None
