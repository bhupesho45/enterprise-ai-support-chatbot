# chatbot/stepwise_conversation.py

"""
Step-by-step conversation handler for issue reporting
Asks one question at a time for better user experience
"""

import re
from datetime import datetime
import uuid


class ConversationState:
    def __init__(self):
        self.current_ticket = None
        self.stage = "initial"  # initial, asking_name, asking_email, asking_problem, asking_details, completed
        self.user_info = {}
        self.problem_details = {}
        self.original_message = ""


def start_issue_collection(user_message):
    """Start step-by-step issue collection"""
    state = ConversationState()
    state.original_message = user_message
    state.stage = "asking_name"
    
    response = "Hi! I'll help you create a support ticket. Let's start with your name:"
    
    return state, response


def process_name(state, user_message):
    """Process user's name and ask for email"""
    name = user_message.strip()
    if len(name) < 2:
        return state, "Please enter a valid name (at least 2 characters):"
    
    state.user_info['name'] = name
    state.stage = "asking_email"
    
    response = f"Thanks, {name}! Now, what's your email address?"
    return state, response


def process_email(state, user_message):
    """Process user's email and ask for problem description"""
    email = user_message.strip()
    
    # Simple email validation
    email_pattern = r'^[^@]+@[^@]+\.[^@]+$'
    if not re.match(email_pattern, email):
        return state, "Please enter a valid email address (e.g., name@company.com):"
    
    state.user_info['email'] = email
    state.stage = "asking_problem"
    
    response = "Great! Now, please describe your problem in detail:"
    return state, response


def process_problem(state, user_message):
    """Process problem description and ask for issue type"""
    problem = user_message.strip()
    if len(problem) < 5:
        return state, "Please provide more details about your problem:"
    
    state.problem_details['description'] = problem
    state.stage = "asking_details"
    
    # Determine issue type and ask specific questions
    problem_lower = problem.lower()
    
    if "vpn" in problem_lower:
        state.problem_details['issue_type'] = "ACCESS_REQUEST"
        response = "Thanks for the details! What type of VPN issue are you experiencing?\n\n1. Cannot connect to VPN\n2. VPN keeps disconnecting\n3. Slow VPN performance\n4. Other VPN issue\n\nPlease reply with the number (1-4):"
    
    elif "leave" in problem_lower:
        state.problem_details['issue_type'] = "HR"
        response = "I understand you have a leave-related question. What type of leave request is this?\n\n1. Annual leave\n2. Sick leave\n3. Casual leave\n4. Emergency leave\n5. Paternity/Maternity leave\n\nPlease reply with the number (1-5):"
    
    elif "laptop" in problem_lower or "computer" in problem_lower:
        state.problem_details['issue_type'] = "IT_SUPPORT"
        response = "Got it! What laptop/computer issue are you facing?\n\n1. Not turning on\n2. Slow performance\n3. Software not working\n4. Hardware issue\n5. Network connectivity\n\nPlease reply with the number (1-5):"
    
    else:
        state.problem_details['issue_type'] = "IT_SUPPORT"
        response = "Thanks! What best describes your issue?\n\n1. Software problem\n2. Hardware issue\n3. Network/Internet issue\n4. Access/Permission issue\n5. Other issue\n\nPlease reply with the number (1-5):"
    
    return state, response


def process_details(state, user_message):
    """Process specific issue details and create ticket"""
    user_input = user_message.strip()
    
    # Map number responses to specific issues
    issue_mapping = {
        "ACCESS_REQUEST": {
            "1": "Cannot connect to VPN",
            "2": "VPN keeps disconnecting", 
            "3": "Slow VPN performance",
            "4": "Other VPN issue"
        },
        "HR": {
            "1": "Annual leave request",
            "2": "Sick leave request",
            "3": "Casual leave request", 
            "4": "Emergency leave request",
            "5": "Paternity/Maternity leave request"
        },
        "IT_SUPPORT": {
            "1": "Software problem",
            "2": "Hardware issue",
            "3": "Network/Internet issue",
            "4": "Access/Permission issue", 
            "5": "Other issue"
        }
    }
    
    issue_type = state.problem_details['issue_type']
    
    if user_input.isdigit() and user_input in issue_mapping.get(issue_type, {}):
        specific_issue = issue_mapping[issue_type][user_input]
    else:
        # Handle text input
        specific_issue = user_input if user_input else "Not specified"
    
    state.problem_details['specific_issue'] = specific_issue
    
    # Create final ticket
    ticket = create_final_ticket(state)
    state.current_ticket = ticket
    state.stage = "completed"
    
    response = generate_confirmation_response(ticket)
    return state, response


def create_final_ticket(state):
    """Create the final ticket with all collected information"""
    
    urgency = extract_urgency(state.problem_details.get('description', ''))
    
    ticket = {
        "id": str(uuid.uuid4())[:8],
        "employee_name": state.user_info['name'],
        "employee_email": state.user_info['email'],
        "issue_type": state.problem_details['issue_type'],
        "problem_description": state.problem_details['description'],
        "specific_issue": state.problem_details['specific_issue'],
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


def generate_confirmation_response(ticket):
    """Generate simple confirmation message"""
    
    response = f"""✅ **Ticket Created Successfully!**

**Ticket Details:**
• Ticket ID: {ticket['id']}
• Name: {ticket['employee_name']}
• Email: {ticket['employee_email']}
• Issue: {ticket['specific_issue']}
• Priority: {ticket['priority']}

**Next Steps:**
• Your ticket has been raised successfully
• The suitable team will handle your problem
• You'll receive email updates at {ticket['employee_email']}
• Support team will contact you within 2-4 hours

**Reference:** #{ticket['id']} | Status: {ticket['status']}

Is there anything else I can help you with?"""

    return response


def handle_stepwise_conversation(user_message, current_state=None):
    """Main stepwise conversation handler"""
    
    try:
        # Start new conversation if no state or completed or initial
        if current_state is None or current_state.stage in ("completed", "initial"):
            return start_issue_collection(user_message)
        
        # Handle based on current stage
        elif current_state.stage == "asking_name":
            return process_name(current_state, user_message)
        
        elif current_state.stage == "asking_email":
            return process_email(current_state, user_message)
        
        elif current_state.stage == "asking_problem":
            return process_problem(current_state, user_message)
        
        elif current_state.stage == "asking_details":
            return process_details(current_state, user_message)
        
        else:
            # Reset to initial state if something goes wrong
            new_state = ConversationState()
            return new_state, "Hi! I'll help you create a support ticket. Let's start with your name:"
    
    except Exception as e:
        print(f"Conversation error: {e}")
        # Reset to initial state on any error
        new_state = ConversationState()
        return new_state, "Hi! I'll help you create a support ticket. Let's start with your name:"
