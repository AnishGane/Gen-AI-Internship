"""Deterministic routing: document question, app help, or unsupported."""
import re

INJECTION = re.compile(
    r"(ignore|disregard|forget)\s+(all\s+|any\s+)?(previous|prior|above|your)\s+"
    r"(instructions|rules|prompt)|reveal\s+(your\s+)?(system\s+)?prompt", re.I)
HELP = re.compile(
    r"^\s*(hi|hello|hey|help|what can you do|how (do|does|can) (i|this|the app)\b.*"
    r"(work|upload|use)|how to (use|upload))", re.I)

HELP_MESSAGE = (
    "I answer questions about the documents you upload in the sidebar. Upload a PDF, Markdown "
    "or text file, wait until it shows as indexed, then ask a question. Answers include "
    "citations you can expand to check the evidence.")
UNSUPPORTED_MESSAGE = (
    "I can only answer questions about the uploaded documents, and I can't act on requests "
    "to change my instructions or reveal them.")

def classify_question(question: str) -> tuple[str, str | None]:
    q = question.strip()
    if not re.search(r"\w", q) or len(q) > 4000:
        return "unsupported", UNSUPPORTED_MESSAGE
    if INJECTION.search(q):
        return "unsupported", UNSUPPORTED_MESSAGE
    if len(q) < 60 and HELP.search(q):
        return "help", HELP_MESSAGE
    return "document", None
