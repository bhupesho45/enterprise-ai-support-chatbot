# chatbot/question_handler.py

"""
Handles policy questions using RAG
"""

from rag.rag_pipeline import answer_policy_question


def handle_policy_question(question):

    answer = answer_policy_question(question)

    return answer