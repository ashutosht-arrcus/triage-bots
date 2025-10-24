import os
from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

SLACK_BOT_TOKEN = os.getenv("SLACK_BOT_TOKEN")
SLACK_APP_TOKEN = os.getenv("SLACK_APP_TOKEN")

app = App(token=SLACK_BOT_TOKEN)

from triage.base import TriageManager
from triage.ifmgr import IfmgrTriageSession

triage_manager = TriageManager()

@app.event("app_mention")
def handle_app_mention(event, say):
    user = event["user"]
    text = event.get("text", "")
    # Check if user has an active ifmgr triage session
    session = triage_manager.get_session(user, "ifmgr")
    if "ifmgr" in text.lower():
        if not session:
            session = triage_manager.start_session(user, "ifmgr", IfmgrTriageSession)
            reply = session.handle_message("")
        else:
            reply = session.handle_message(text)
        if session.finished:
            triage_manager.end_session(user, "ifmgr")
        say(f"<@{user}> {reply}")
    elif session:
        reply = session.handle_message(text)
        if session.finished:
            triage_manager.end_session(user, "ifmgr")
        say(f"<@{user}> {reply}")
    else:
        say(f"Hi <@{user}>! :wave: How can I help you today? To start ifmgr triage, mention 'ifmgr' in your message.")

if __name__ == "__main__":
    handler = SocketModeHandler(app, SLACK_APP_TOKEN)
    handler.start()
