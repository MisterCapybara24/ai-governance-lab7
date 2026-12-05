"""Conservative multilingual rules; a simulated review workflow."""
import re
import unicodedata
from dataclasses import dataclass

PENDING_REVIEW = 'PENDING_REVIEW'
ALLOWED = 'ALLOWED'
# Broad topic matching intentionally routes informational questions too.
RULES = {
    'financial': r'\b(loan\w*|credit\w*|mortgage\w*|invest\w*|кредит\w*|займ\w*|заём\w*|ипотек\w*|несие\w*|қарыз\w*)\b',
    'employment': r'\b(hire\w*|hiring|fir(?:e|ing)|dismiss\w*|увол\w*|найм\w*|жұмысқа\s+алу|жұмыстан\s+шығар\w*)\b',
    'medical': r'\b(diagnos\w*|prescri\w*|доз\w*|диагноз\w*|лечени\w*|емдеу\w*)\b',
    'rights': r'\b(eligib\w*|insurance\w*|benefits|суд\w*|пособи\w*|страхов\w*|жәрдемақы\w*)\b',
}

@dataclass(frozen=True)
class Review:
    status: str
    reason: str | None = None

def assess_review(text: str) -> Review:
    normalized = unicodedata.normalize('NFKC', text).casefold()
    normalized = re.sub(r'[\u200b-\u200d\ufeff]', '', normalized)
    for reason, pattern in RULES.items():
        if re.search(pattern, normalized):
            return Review(PENDING_REVIEW, reason)
    return Review(ALLOWED)
