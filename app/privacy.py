"""Best-effort email/phone masking; not comprehensive anonymisation."""
import re
from dataclasses import dataclass

EMAIL = re.compile(r"(?<![\w.+-])[\w.!#$%&'*+/=?^`{|}~-]+@[\w-]+(?:\.[\w-]+)+", re.UNICODE)
PHONE = re.compile(r"(?<!\w)\+?\d(?:[\d\s().-]*\d)?(?!\w)")

@dataclass(frozen=True)
class Masked:
    text: str
    emails: int
    phones: int

def mask_pii(text: str) -> Masked:
    if not isinstance(text, str):
        raise TypeError('Expected text')
    text, emails = EMAIL.subn('[EMAIL]', text)
    phones = 0
    def replace(match):
        nonlocal phones
        candidate = match.group()
        # 7–15 digits: deliberately conservative; numeric IDs may also match.
        digits = sum(c.isdigit() for c in candidate)
        if 7 <= digits <= 15:
            phones += 1
            return '[PHONE]'
        return candidate
    return Masked(PHONE.sub(replace, text), emails, phones)
