# chatbot/issue_handler.py

"""
Creates issue ticket with interactive conversation
"""

from datetime import datetime
import uuid
import re


def create_issue_ticket(user_message, employee_info=None):
    """
    Create issue ticket with enhanced information gathering
    """
    message = user_message.lower()
    
    # Determine issue type
    if "vpn" in message:
        issue_type = "ACCESS_REQUEST"
        follow_up_questions = [
            "What type of VPN issue are you experiencing?",
            "• Cannot connect to VPN",
            "• VPN keeps disconnecting", 
            "• Slow VPN performance",
            "• Other VPN issue"
        ]
    elif "leave" in message:
        issue_type = "HR"
        follow_up_questions = [
            "What type of leave request is this?",
            "• Annual leave",
            "• Sick leave", 
            "• Casual leave",
            "• Emergency leave",
            "• Maternity/Paternity leave"
        ]
    elif "laptop" in message or "computer" in message:
        issue_type = "IT_SUPPORT"
        follow_up_questions = [
            "What laptop/computer issue are you facing?",
            "• Not turning on",
            "• Slow performance",
            "• Software not working",
            "• Hardware issue",
            "• Network connectivity"
        ]
    else:
        issue_type = "IT_SUPPORT"
        follow_up_questions = [
            "Please provide more details about your issue:",
            "• What specific problem are you experiencing?",
            "• When did this issue start?",
            "• Have you tried any solutions already?",
            "• What is the urgency level?"
        ]

    # Extract additional information from message
    urgency = extract_urgency(user_message)
    
    ticket = {
        "id": str(uuid.uuid4())[:8],
        "employee_name": employee_info.get("name", "Unknown") if employee_info else "Unknown",
        "employee_email": employee_info.get("email", "unknown@company.com") if employee_info else "unknown@company.com",
        "issue_type": issue_type,
        "problem_description": user_message,
        "priority": determine_priority(urgency, issue_type),
        "date_reported": str(datetime.now()),
        "status": "Open",
        "urgency_level": urgency,
        "follow_up_questions": follow_up_questions
    }

    return ticket


def extract_urgency(message):
    """Extract urgency level from message"""
    urgent_keywords = ["urgent", "emergency", "critical", "asap", "immediately", "blocking"]
    high_keywords = ["high", "important", "soon", "quickly"]
    
    message_lower = message.lower()
    
    if any(keyword in message_lower for keyword in urgent_keywords):
        return "URGENT"
    elif any(keyword in message_lower for keyword in high_keywords):
        return "HIGH"
    else:
        return "MEDIUM"


def determine_priority(urgency, issue_type):
    """Determine ticket priority based on urgency and issue type"""
    if urgency == "URGENT":
        return "Critical"
    elif urgency == "HIGH":
        return "High"
    elif issue_type == "ACCESS_REQUEST":
        return "Medium"
    else:
        return "Medium"


def generate_follow_up_response(ticket):
    """Generate helpful response with follow-up questions"""
    response = f"""I've created your support ticket #{ticket['id']} for {ticket['issue_type'].replace('_', ' ').title()}.

**Issue Details:**
- Type: {ticket['issue_type'].replace('_', ' ').title()}
- Priority: {ticket['priority']}
- Description: {ticket['problem_description']}

**To help resolve your issue faster, please provide:**

{chr(10).join([f"• {q}" for q in ticket['follow_up_questions']])}

**Next Steps:**
1. Reply with the additional details above
2. I'll update your ticket accordingly
3. You'll receive email updates at {ticket['employee_email']}

**Reference:** Ticket #{ticket['id']} | Status: {ticket['status']}

Is there anything else I can help you with regarding this issue?"""

    return response