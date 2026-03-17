# chatbot/form_handler.py

"""
Form-based issue handler - collects all information at once
"""

import uuid
import re
from datetime import datetime

def generate_unique_ticket_id():
    """Generate unique ticket ID"""
    timestamp = datetime.now().strftime("%Y%m%d")
    random_part = str(uuid.uuid4())[:8]
    return f"TK{timestamp}{random_part.upper()}"

def determine_issue_type_and_urgency(message):
    """Determine issue type and urgency from message"""
    message_lower = message.lower()
    
    # Issue type mapping
    issue_types = {
        'laptop': 'Hardware Issue',
        'vpn': 'Network Issue',
        'network': 'Network Issue',
        'password': 'Access Issue',
        'login': 'Access Issue',
        'software': 'Software Issue',
        'printer': 'Hardware Issue',
        'email': 'Network Issue',
        'internet': 'Network Issue',
        'slow': 'Performance Issue',
        'crash': 'Software Issue',
        'error': 'Software Issue'
    }
    
    # Find matching issue type
    issue_type = 'General Issue'
    for keyword, type_name in issue_types.items():
        if keyword in message_lower:
            issue_type = type_name
            break
    
    # Determine urgency
    urgency_indicators = ['urgent', 'emergency', 'critical', 'asap', 'immediately', 'cannot work']
    urgency = 'High' if any(indicator in message_lower for indicator in urgency_indicators) else 'Medium'
    
    return issue_type, urgency

def determine_priority(issue_type, urgency):
    """Determine priority based on issue type and urgency"""
    if urgency == 'High':
        return 'High'
    
    priority_mapping = {
        'Hardware Issue': 'Medium',
        'Network Issue': 'Medium',
        'Access Issue': 'High',
        'Software Issue': 'Medium',
        'Performance Issue': 'Low'
    }
    
    return priority_mapping.get(issue_type, 'Medium')

def create_ticket_from_form(name, email, problem_description, original_message=""):
    """Create complete ticket from form data"""
    
    # Generate unique ticket ID
    ticket_id = generate_unique_ticket_id()
    
    # Analyze the original message for issue type and urgency
    issue_type, urgency = determine_issue_type_and_urgency(original_message)
    priority = determine_priority(issue_type, urgency)
    
    # Create comprehensive ticket
    ticket = {
        'ticket_id': ticket_id,
        'name': name,
        'email': email,
        'issue_type': issue_type,
        'urgency': urgency,
        'priority': priority,
        'problem_description': problem_description,
        'original_message': original_message,
        'timestamp': datetime.now().isoformat(),
        'status': 'Open',
        'created_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }
    
    return ticket

def generate_form_response(ticket):
    """Generate response for successful ticket creation"""
    
    response = f"""✅ **Ticket Created Successfully!**

**Ticket Details:**
• Ticket ID: {ticket['ticket_id']}
• Name: {ticket['name']}
• Email: {ticket['email']}
• Issue Type: {ticket['issue_type']}
• Priority: {ticket['priority']}
• Status: {ticket['status']}

**Problem Description:**
{ticket['problem_description']}

**Next Steps:**
• Your ticket has been raised successfully
• The suitable team will handle your problem
• You'll receive email updates at {ticket['email']}
• Support team will contact you within 2-4 hours

**Reference:** #{ticket['ticket_id']} | Status: {ticket['status']}

Is there anything else I can help you with?"""
    
    return response

def extract_form_data(message):
    """Extract structured data from form-style message"""
    
    # Try to extract structured information
    lines = message.split('\n')
    data = {
        'name': '',
        'email': '',
        'problem': ''
    }
    
    for line in lines:
        line = line.strip().lower()
        
        # Extract name
        if any(keyword in line for keyword in ['name:', 'name', 'my name is', 'i am']):
            name_match = re.search(r'([A-Za-z\s]{2,50})', line)
            if name_match:
                data['name'] = name_match.group(1).strip()
        
        # Extract email
        if any(keyword in line for keyword in ['email:', 'email', 'my email is', 'email address']):
            email_match = re.search(r'([\w\.-]+@[\w\.-]+\.\w+)', line)
            if email_match:
                data['email'] = email_match.group(1).strip()
        
        # Extract problem
        if any(keyword in line for keyword in ['problem:', 'problem', 'issue:', 'issue', 'description:', 'help me with']):
            # Take the rest of the line as problem
            problem_part = line.split(':', 1)[-1] if ':' in line else line
            if problem_part:
                data['problem'] = problem_part.strip()
    
    # Fallback: if no structured data found, try to extract from message
    if not data['name'] and not data['email'] and not data['problem']:
        # Simple extraction for unstructured messages
        words = message.split()
        if len(words) >= 3:
            # Assume first word is name, look for email, rest is problem
            data['name'] = words[0] if len(words[0]) > 2 else 'Unknown'
            
            # Look for email in message
            for word in words:
                if '@' in word and '.' in word:
                    data['email'] = word
                    break
            
            # Rest is problem
            if data['email']:
                email_idx = words.index(data['email'])
                data['problem'] = ' '.join(words[email_idx + 1:])
            else:
                data['problem'] = ' '.join(words[1:])
    
    return data

def handle_form_submission(message):
    """Handle form-based ticket submission"""
    
    # Extract structured data
    form_data = extract_form_data(message)
    
    # Validate required fields
    if not form_data['name']:
        return """📝 **Please provide your information:**

**Required Information:**
• Name: Your full name
• Email: Your company email address  
• Problem: Detailed description of your issue

**Example:**
Name: John Doe
Email: john.doe@company.com
Problem: My laptop is not turning on and I have a deadline today

Please provide all information to create your ticket."""
    
    if not form_data['email']:
        return """📧 **Email Required**

Please provide your company email address to create the ticket.

Example: john.doe@company.com"""
    
    if not form_data['problem']:
        return """📝 **Problem Description Required**

Please provide a detailed description of your issue.

Example: My laptop is not working and I need it for an important meeting."""
    
    # Create ticket
    ticket = create_ticket_from_form(
        form_data['name'],
        form_data['email'],
        form_data['problem'],
        message
    )
    
    # Generate response
    response = generate_form_response(ticket)
    
    return response, ticket
