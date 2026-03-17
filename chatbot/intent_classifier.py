# chatbot/intent_classifier.py

"""
Detect user intent from message
"""

def detect_intent(message: str, session_state=None):
    """
    Detect intent from message with conversation context awareness
    """
    message = message.lower()

    # If we're in an active conversation, continue with issue reporting
    if session_state and hasattr(session_state, 'stage') and session_state.stage != "initial":
        return "issue_reporting"

    policy_keywords = [
        "policy",
        "leave policy",
        "holiday policy",
        "maternity leave"
    ]

    issue_keywords = [
        "not working",
        "laptop",
        "vpn",
        "slow",
        "network",
        "problem",
        "issue"
    ]

    for keyword in policy_keywords:
        if keyword in message:
            return "policy_question"

    for keyword in issue_keywords:
        if keyword in message:
            return "issue_reporting"

    return "general_query"