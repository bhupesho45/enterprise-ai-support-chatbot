# rag/rag_fixed.py

"""
Fixed RAG implementation with proper policy answers
"""

import pickle
import os
from dotenv import load_dotenv
from groq import Groq

# Load environment variables
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

def load_policy_data():
    """Load and process policy data"""
    try:
        with open("data/policies/company_policies.txt", 'r', encoding='utf-8') as f:
            policy_text = f.read()
        return policy_text
    except FileNotFoundError:
        return None

def answer_policy_question_fixed(question):
    """Fixed RAG implementation with proper policy answers"""
    
    # Load policy data
    policy_text = load_policy_data()
    if not policy_text:
        return "Sorry, policy database is not available. Please contact HR."
    
    question_lower = question.lower()
    
    # Check for API key
    if not GROQ_API_KEY or GROQ_API_KEY == "your_groq_api_key_here":
        return "Please configure your Groq API key in .env file to enable AI responses."
    
    # Create context based on question keywords
    context = ""
    if any(keyword in question_lower for keyword in ["leave", "holiday", "vacation"]):
        context = extract_leave_policy(policy_text)
    elif any(keyword in question_lower for keyword in ["work from home", "wfh", "remote", "home"]):
        context = extract_wfh_policy(policy_text)
    elif any(keyword in question_lower for keyword in ["sick", "medical", "health"]):
        context = extract_sick_policy(policy_text)
    elif any(keyword in question_lower for keyword in ["emergency", "urgent", "crisis"]):
        context = extract_emergency_policy(policy_text)
    elif any(keyword in question_lower for keyword in ["paternity", "maternity", "parental", "pregnancy", "pregnant"]):
        context = extract_paternity_policy(policy_text)
    else:
        context = policy_text  # Use full policy for general questions
    
    # Use Groq for intelligent response
    try:
        client = Groq(api_key=GROQ_API_KEY)
        
        prompt = f"""You are a helpful HR assistant. Answer the employee's question based ONLY on the provided company policy. Be clear, concise, and professional.

Company Policy:
{context}

Employee Question: {question}

Instructions:
1. Answer based ONLY on the provided policy
2. Be specific and include numbers/dates when mentioned
3. If policy doesn't cover the question, say "This specific situation is not covered in the current policy. Please contact HR for guidance."
4. Keep response under 200 words
5. Use bullet points for clarity when appropriate
6. Format response with proper line breaks and spacing for readability
7. Ensure professional formatting without awkward line breaks in the middle of sentences

Answer:"""
        
        response = client.chat.completions.create(
            model="llama3-8b-8192",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=500,
            temperature=0.3
        )
        
        # Clean up response formatting
        cleaned_response = response.choices[0].message.content.strip()
        
        # Fix awkward line breaks and spacing issues
        cleaned_response = cleaned_response.replace('\n ', '\n').replace(' \n', '\n')
        
        # Remove excessive line breaks and normalize spacing
        lines = cleaned_response.split('\n')
        formatted_lines = []
        for line in lines:
            stripped_line = line.strip()
            if not stripped_line:
                continue
                
            # Ensure bullet points are properly formatted
            if stripped_line.startswith('•') and len(stripped_line) > 80:
                # Split long bullet points at reasonable break points
                words = stripped_line[2:].split()
                current_line = ''
                for word in words:
                    if len(current_line + ' ' + word) <= 75:
                        current_line += ' ' + word
                    else:
                        formatted_lines.append('•' + current_line)
                        current_line = '  ' + word
                if current_line.strip():
                    formatted_lines.append('•' + current_line)
            else:
                formatted_lines.append(stripped_line)
        
        # Final cleanup - ensure no broken lines
        final_response = '\n'.join(formatted_lines)
        final_response = final_response.replace('\n\n\n', '\n\n').replace('\n\n\n', '\n\n')
        
        return final_response
        
    except Exception as e:
        # Fallback to keyword-based answers
        return get_fallback_answer(question_lower, policy_text)


def extract_leave_policy(policy_text):
    """Extract leave policy section"""
    lines = policy_text.split('\n')
    leave_section = []
    in_leave_section = False
    
    for line in lines:
        if 'Leave Policy' in line:
            in_leave_section = True
        elif in_leave_section and (line.strip() == '' or any(keyword in line for keyword in ['Work from Home', 'Emergency Leave', 'Paternity Leave'])):
            break
        elif in_leave_section:
            leave_section.append(line)
    
    return '\n'.join(leave_section)


def extract_wfh_policy(policy_text):
    """Extract work from home policy section"""
    lines = policy_text.split('\n')
    wfh_section = []
    in_wfh_section = False
    
    for line in lines:
        if 'Work from Home' in line:
            in_wfh_section = True
        elif in_wfh_section and (line.strip() == '' or any(keyword in line for keyword in ['Emergency Leave', 'Paternity Leave'])):
            break
        elif in_wfh_section:
            wfh_section.append(line)
    
    return '\n'.join(wfh_section)


def extract_sick_policy(policy_text):
    """Extract sick leave section"""
    lines = policy_text.split('\n')
    sick_section = []
    in_sick_section = False
    
    for line in lines:
        if 'Sick Leave' in line:
            in_sick_section = True
        elif in_sick_section and (line.strip() == '' or any(keyword in line for keyword in ['Casual Leave', 'Emergency Leave'])):
            break
        elif in_sick_section:
            sick_section.append(line)
    
    return '\n'.join(sick_section)


def extract_emergency_policy(policy_text):
    """Extract emergency leave section"""
    lines = policy_text.split('\n')
    emergency_section = []
    in_emergency_section = False
    
    for line in lines:
        if 'Emergency Leave' in line:
            in_emergency_section = True
        elif in_emergency_section and (line.strip() == '' or any(keyword in line for keyword in ['Paternity Leave'])):
            break
        elif in_emergency_section:
            emergency_section.append(line)
    
    return '\n'.join(emergency_section)


def extract_paternity_policy(policy_text):
    """Extract paternity and maternity leave section"""
    lines = policy_text.split('\n')
    paternity_section = []
    in_paternity_section = False
    
    for line in lines:
        if 'Paternity Leave Policy' in line:
            in_paternity_section = True
        elif in_paternity_section:
            paternity_section.append(line)
        elif in_paternity_section and (line.strip() == '' or any(keyword in line for keyword in ['Work from Home'])):
            break
    
    return '\n'.join(paternity_section)


def get_fallback_answer(question, policy_text):
    """Fallback answers when AI fails"""
    
    if any(keyword in question for keyword in ["maternity", "pregnancy", "pregnant"]):
        return """Based on company policy:

**Maternity Leave Policy:**
• **Duration:** 180 days (6 months) of paid maternity leave
• **Prenatal Leave:** Up to 45 days before expected delivery date
• **Requirements:** Medical certification and 8 weeks advance notice
• **Job Protection:** Position protected during leave
• **Return Rights:** Same or equivalent position after leave
• **Additional Leave:** Available for complications with medical approval

**Paternity Leave Policy:**
• **Duration:** 14 days of paid paternity leave
• **Timeline:** Must be taken within 6 months of birth/adoption
• **Requirements:** Proof of birth/adoption and 4 weeks advance notice
• **Flexibility:** Can be taken consecutively or split with approval

**Parental Benefits:**
• Flexible work arrangements available
• Part-time options for work-life balance
• Extended leave options for special circumstances
• Contact HR for individual needs assessment

For specific questions about parental leave, please contact HR at hr@company.com."""
    
    elif any(keyword in question for keyword in ["leave", "holiday", "vacation"]):
        return """Based on company policy:

• **Annual Leave:** 20 days per calendar year
• **Casual Leave:** 12 days per year
• **Sick Leave:** 10 days per year with medical certificate
• **Emergency Leave:** Up to 3 days for genuine emergencies
• **Leave Approval:** Must be approved by reporting manager
• **Advance Notice:** Submit requests at least 3 days in advance
• **Carry Forward:** Up to 10 days of annual leave can be carried forward

For specific situations, please contact HR."""
    
    elif any(keyword in question for keyword in ["work from home", "wfh", "remote"]):
        return """Based on company policy:

• **WFH Eligibility:** Available to employees after 3 months of service
• **Frequency:** Up to 2 days per week with manager approval
• **Equipment:** Company provides laptop and necessary accessories
• **Communication:** Must be available during working hours
• **Security:** Follow company security protocols for home office setup
• **Approval:** Required from direct manager with valid business reason

For specific requests, please discuss with your manager."""
    
    else:
        return """I can help with questions about:
• Leave policies (annual, sick, casual, emergency, paternity)
• Work from home arrangements
• Company policies and procedures

For specific situations not covered in our policies, please contact HR directly at hr@company.com."""
