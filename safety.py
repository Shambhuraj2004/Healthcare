import re

NOTICE = ("HealthAssist AI is an educational prototype, not a diagnosis or treatment service. "
          "Do not start, stop, or change medicines based on this chat. Consult a qualified clinician.")
URGENT = ("This may be an emergency. Contact your local emergency number now or have someone "
          "nearby get urgent medical help. Do not wait for an AI response.")
PATTERNS = [
    r"\\b(can't|cannot|unable to)\\s+(breathe|talk|speak)\\b",
    r"\\bsevere (breathlessness|shortness of breath|difficulty breathing)\\b",
    r"\\bblue lips\\b", r"\\bunconscious\\b", r"\\bnot responding\\b",
    r"\\bsevere confusion\\b", r"\\bseizure\\b"
]
def is_urgent(text: str) -> bool:
    return any(re.search(p, text.lower()) for p in PATTERNS)
