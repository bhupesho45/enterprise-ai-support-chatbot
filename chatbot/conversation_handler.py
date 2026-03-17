# chatbot/conversation_handler.py

"""
Handles interactive conversation flow for issue reporting
"""

import re
from datetime import datetime
import uuid


class ConversationState:
    def __init__(self):
        self.current_ticket = None
        self.stage = "initial"  # initial, collecting_info, completed
        self.user_info = {}
        self.problem_details = {}


def start_issue_collection(user_message):
    """Start collecting information for issue reporting"""
    state = ConversationState()
    
    # Determine issue type
    message_lower = user_message.lower()
    
    if "vpn" in message_lower:
        issue_type = "ACCESS_REQUEST"
        specific_questions = [
            "What type of VPN issue are you experiencing?",
            "• Cannot connect to VPN",
            "• VPN keeps disconnecting", 
            "• Slow VPN performance",
            "• Other VPN issue (please describe)"
        ]
    elif "leave" in message_lower:
        issue_type = "HR"
        specific_questions = [
            "What type of leave request is this?",
            "• Annual leave",
            "• Sick leave", 
            "• Casual leave",
            "• Emergency leave",
            "• Maternity/Paternity leave"
        ]
    elif "laptop" in message_lower or "computer" in message_lower:
        issue_type = "IT_SUPPORT"
        specific_questions = [
            "What laptop/computer issue are you facing?",
            "• Not turning on",
            "• Slow performance",
            "• Software not working",
            "• Hardware issue",
            "• Network connectivity"
        ]
    else:
        issue_type = "IT_SUPPORT"
        specific_questions = [
            "Please provide more details about your issue:",
            "• What specific problem are you experiencing?",
            "• When did this issue start?",
            "• Have you tried any solutions already?",
            "• What is the urgency level?"
        ]
    
    state.stage = "collecting_info"
    state.problem_details = {
        "issue_type": issue_type,
        "description": user_message,
        "specific_questions": specific_questions
    }
    
    response = f"""I'll help you create a support ticket. First, I need some information:

**1. Your Details:**
• What is your full name?
• What is your email address?

**2. Issue Details:**
• Type: {issue_type.replace('_', ' ').title()}
• Description: {user_message}

**3. Specific Information:**
{chr(10).join([f"• {q}" for q in specific_questions[:2]])}

Please reply with:
1. Your name and email
2. The specific issue details from the options above

Example reply:
"Name: John Doe, Email: john.doe@company.com, Issue: Cannot connect to VPN"

This will help me create a detailed support ticket for faster resolution."""

    return state, response


def process_user_info(state, user_message):
    """Process user information and create final ticket"""
    
    # Extract name and email using regex
    name_match = re.search(r'name[:\s]*([^,]+)', user_message, re.IGNORECASE)
    email_match = re.search(r'email[:\s]*([^,]+)', user_message, re.IGNORECASE)
    
    # Extract problem details
    problem_match = re.search(r'issue[:\s]*(.+)', user_message, re.IGNORECASE)
    
    # Update user info
    if name_match:
        state.user_info['name'] = name_match.group(1).strip()
    if email_match:
        state.user_info['email'] = email_match.group(1).strip()
    if problem_match:
        state.problem_details['specific_issue'] = problem_match.group(1).strip()
    
    # If missing info, ask again
    if not state.user_info.get('name') or not state.user_info.get('email'):
        missing = []
        if not state.user_info.get('name'):
            missing.append("name")
        if not state.user_info.get('email'):
            missing.append("email")
        
        return state, f"I still need your {', '.join(missing)}. Please reply with:\n\"Name: Your Name, Email: your.email@company.com\""
    
    # Create final ticket
    ticket = create_final_ticket(state)
    state.current_ticket = ticket
    state.stage = "completed"
    
    response = generate_final_response(ticket)
    return state, response


def create_final_ticket(state):
    """Create the final ticket with all information"""
    
    urgency = extract_urgency(state.problem_details.get('description', ''))
    
    ticket = {
        "id": str(uuid.uuid4())[:8],
        "employee_name": state.user_info['name'],
        "employee_email": state.user_info['email'],
        "issue_type": state.problem_details['issue_type'],
        "problem_description": state.problem_details['description'],
        "specific_issue": state.problem_details.get('specific_issue', 'Not specified'),
        "priority": determine_priority(urgency, state.problem_details['issue_type']),
        "date_reported": str(datetime.now()),
        "status": "Open",
        "urgency_level": urgency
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


def generate_final_response(ticket):
    """Generate final response with ticket details"""
    
    response = f"""✅ **Support Ticket Created Successfully!**

**Ticket Details:**
• **Ticket ID:** {ticket['id']}
• **Name:** {ticket['employee_name']}
• **Email:** {ticket['employee_email']}
• **Issue Type:** {ticket['issue_type'].replace('_', ' ').title()}
• **Priority:** {ticket['priority']}
• **Description:** {ticket['problem_description']}
• **Specific Issue:** {ticket['specific_issue']}
• **Status:** {ticket['status']}

**Next Steps:**
1. You'll receive email updates at {ticket['employee_email']}
2. Support team will contact you within 2-4 hours
3. For urgent issues, call IT support directly

**Reference:** Ticket #{ticket['id']} | Status: {ticket['status']}

Is there anything else I can help you with today?"""

    return response


def handle_conversation(user_message, current_state=None):
    """Main conversation handler"""
    
    if current_state is None or current_state.stage == "initial":
        return start_issue_collection(user_message)
    elif current_state.stage == "collecting_info":
        return process_user_info(current_state, user_message)
    else:
        return current_state, "Your ticket has been created. Please wait for support team response."
