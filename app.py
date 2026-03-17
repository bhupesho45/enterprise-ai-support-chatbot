from fastapi import FastAPI, Request, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from typing import Optional

from chatbot.intent_classifier import detect_intent
from chatbot.issue_handler import create_issue_ticket, generate_follow_up_response
from chatbot.stepwise_conversation import handle_stepwise_conversation, ConversationState
from chatbot.form_handler import handle_form_submission

from rag_fixed import answer_policy_question_fixed as answer_policy_question

from services.webhook_service import send_ticket_to_webhook
from services.excel_logger import save_ticket


app = FastAPI()

templates = Jinja2Templates(directory="templates")

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None

# Simple in-memory session storage (for demo purposes)
import threading
from collections import defaultdict

# Use regular dictionary for session storage
session_lock = threading.Lock()
user_sessions = {}

@app.get("/")
def home(request: Request):
    return templates.TemplateResponse("chat.html", {"request": request})

@app.get("/debug")
def debug_sessions():
    """Debug endpoint to check session state"""
    return {
        "sessions": list(user_sessions.keys()),
        "count": len(user_sessions),
        "details": {
            sid: {
                "stage": state.stage,
                "user_info": state.user_info,
                "problem_details": state.problem_details
            }
            for sid, state in user_sessions.items()
        }
    }

@app.get("/api")
def api():
    return {"message": "Enterprise AI Support Bot API Running"}

@app.post("/chat")
def chat(request: ChatRequest):
    try:
        user_message = request.message.strip()
        session_id = request.session_id or "default"
        
        print(f"DEBUG: Session ID: {session_id}")
        print(f"DEBUG: Message: {user_message}")
        print(f"DEBUG: Current sessions: {list(user_sessions.keys())}")
        
        if not user_message:
            return {
                "intent": "error",
                "response": "Please enter a message."
            }

        # Get or create conversation state for intent detection
        current_state = user_sessions.get(session_id)
        
        if current_state is None:
            current_state = ConversationState()
        
        if current_state.stage not in ("initial", "completed"):
            intent = "issue_reporting"  # already mid-flow, skip detection
        else:
            intent = detect_intent(user_message, current_state)
        print(f"DEBUG: Intent: {intent}")
        
        # FORCE DEBUG: Always log session info
        print(f"FORCE DEBUG: Session ID: {session_id}")
        print(f"FORCE DEBUG: Message: {user_message}")
        print(f"FORCE DEBUG: Current sessions: {list(user_sessions.keys())}")
        print(f"FORCE DEBUG: Current state stage: {current_state.stage if current_state else 'None'}")
        print(f"FORCE DEBUG: Current state stage: {current_state.stage}")
        print(f"FORCE DEBUG: Intent result: {intent}")
        print(f"FORCE DEBUG: About to check intent == 'issue_reporting'")
        
        if intent == "policy_question":
            print("FORCE DEBUG: Taking policy_question branch")
            response = answer_policy_question(user_message)

        elif intent == "issue_reporting":
            print("FORCE DEBUG: Taking issue_reporting branch")
            print(f"DEBUG: Current stage: {current_state.stage}")
            print(f"DEBUG: Session exists: {session_id in user_sessions}")
            
            # Check if message looks like a form submission
            form_keywords = ['name:', 'email:', 'problem:', 'issue:', 'description:']
            message_lower = user_message.lower()
            
            if any(keyword in message_lower for keyword in form_keywords):
                print("FORCE DEBUG: Using form-based submission")
                # Handle form-based submission
                response, ticket = handle_form_submission(user_message)
                
                # Save ticket if created successfully
                if ticket:
                    try:
                        send_ticket_to_webhook(ticket)
                    except Exception as e:
                        print(f"Webhook failed: {e}")
                    
                    try:
                        save_ticket(ticket)
                    except Exception as e:
                        print(f"Excel save failed: {e}")
                    
                    print(f"FORCE DEBUG: Form ticket created: {ticket['ticket_id']}")
            else:
                print("FORCE DEBUG: Using stepwise conversation")
                # Handle stepwise conversation flow
                new_state, response = handle_stepwise_conversation(user_message, current_state)
                print(f"DEBUG: New state stage BEFORE saving: {new_state.stage}")
                
                # FORCE DEBUG: Check if new_state is correct
                print(f"FORCE DEBUG: New state created with stage: {new_state.stage}")
                print(f"FORCE DEBUG: About to save session for {session_id}")
                
                # Save session with explicit logging
                with session_lock:
                    user_sessions[session_id] = new_state
                    print(f"FORCE DEBUG: Session saved with lock")
                    print(f"FORCE DEBUG: Session stage after saving: {user_sessions[session_id].stage}")
                    print(f"FORCE DEBUG: Total sessions after save: {len(user_sessions)}")
                
                print(f"DEBUG: New state stage AFTER saving: {user_sessions[session_id].stage}")
                print(f"DEBUG: Session saved: {session_id in user_sessions}")
                print(f"DEBUG: Total sessions: {len(user_sessions)}")
                print(f"DEBUG: All session keys: {list(user_sessions.keys())}")
                
                # If ticket is completed, save it
                if new_state.stage == "completed" and new_state.current_ticket:
                    try:
                        send_ticket_to_webhook(new_state.current_ticket)
                    except Exception as e:
                        print(f"Webhook failed: {e}")
                    
                    try:
                        save_ticket(new_state.current_ticket)
                    except Exception as e:
                        print(f"Excel save failed: {e}")
                    
                    # Clear session after successful ticket creation
                    with session_lock:
                        del user_sessions[session_id]   # fully remove — next message starts clean
                    print(f"DEBUG: Session cleared after ticket completion")

        else:
            print("FORCE DEBUG: Taking general_query branch")
            response = "Please ask a policy question or report an issue. You can ask about leave policies, work from home policies, or report IT issues like laptop problems or VPN connectivity."

        return {
            "intent": intent,
            "response": response,
            "session_id": session_id
        }
        
    except Exception as e:
        print(f"Chat endpoint error: {e}")
        return {
            "intent": "error",
            "response": "I'm experiencing technical difficulties. Please try again later or contact support directly."
        }