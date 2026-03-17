# services/excel_logger.py

"""
Excel Logger

Stores issue tickets in Excel file with enhanced data
"""

import pandas as pd
import os
from datetime import datetime


FILE_PATH = "data/tickets.xlsx"


def save_ticket(ticket):
    """Save ticket to Excel with all available information"""
    
    # Prepare ticket data for Excel
    ticket_data = {
        "Ticket ID": ticket.get("id", ""),
        "Employee Name": ticket.get("employee_name", "Unknown"),
        "Employee Email": ticket.get("employee_email", "unknown@company.com"),
        "Issue Type": ticket.get("issue_type", "").replace("_", " ").title(),
        "Problem Description": ticket.get("problem_description", ""),
        "Priority": ticket.get("priority", "Medium"),
        "Urgency Level": ticket.get("urgency_level", "MEDIUM"),
        "Status": ticket.get("status", "Open"),
        "Date Reported": ticket.get("date_reported", ""),
        "Processed Date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    
    df = pd.DataFrame([ticket_data])

    if os.path.exists(FILE_PATH):
        existing = pd.read_excel(FILE_PATH)
        updated = pd.concat([existing, df], ignore_index=True)
    else:
        updated = df

    updated.to_excel(FILE_PATH, index=False, engine='openpyxl')
    print(f"Ticket {ticket.get('id')} saved to Excel successfully")