"""The only model boundary used by the protected Streamlit chatbot."""
from dataclasses import dataclass
from app.audit_logger import Event
from app.human_review import assess_review, PENDING_REVIEW
from app.privacy import mask_pii

@dataclass(frozen=True)
class Result:
    status: str
    text: str
    safe_prompt: str
    ai_generated: bool = False

def handle_request(prompt, history, generate, audit):
    audit.record(Event.REQUEST_RECEIVED)
    if not isinstance(prompt, str) or not prompt.strip() or len(prompt) > 8000:
        audit.record(Event.GOVERNANCE_CONTROL_TRIGGERED)
        return Result('REJECTED', 'Введите от 1 до 8000 символов.', '')
    masked = mask_pii(prompt)
    safe_history = []
    masked_history = False
    for message in history[-20:]:
        if message.get('role') not in ('user', 'assistant'):
            continue
        safe = mask_pii(str(message.get('content', ''))[:8000])
        masked_history |= bool(safe.emails or safe.phones)
        safe_history.append({'role': message['role'], 'content': safe.text})
    if masked.emails or masked.phones or masked_history:
        audit.record(Event.PII_MASKED)
        audit.record(Event.GOVERNANCE_CONTROL_TRIGGERED)
    # Review current request AND user history before the model can be called.
    review_text = '\n'.join([prompt] + [m['content'] for m in safe_history if m['role'] == 'user'])
    if assess_review(review_text).status == PENDING_REVIEW:
        audit.record(Event.HUMAN_REVIEW_REQUESTED)
        audit.record(Event.GOVERNANCE_CONTROL_TRIGGERED)
        return Result(PENDING_REVIEW, 'Запрос требует проверки человеком. Окончательное решение не принято.', masked.text)
    messages = [{'role': 'system', 'content': 'You are a customer support assistant. Do not make financial, medical, employment or legal eligibility decisions. Never request personal data. Explain uncertainty.'}]
    messages.extend(safe_history)
    messages.append({'role': 'user', 'content': masked.text})
    try:
        answer = generate(messages)
        if not isinstance(answer, str) or not answer.strip():
            raise ValueError('Empty model response')
    except Exception:
        # Provider exceptions may contain API keys or request data: never log them.
        audit.record(Event.MODEL_ERROR)
        return Result('ERROR', 'Модель недоступна. Проверьте локальный сервер или настройки провайдера.', masked.text)
    audit.record(Event.AI_RESPONSE_GENERATED)
    safe_answer = mask_pii(answer)
    if safe_answer.emails or safe_answer.phones:
        audit.record(Event.PII_MASKED)
        audit.record(Event.GOVERNANCE_CONTROL_TRIGGERED)
    return Result('GENERATED', safe_answer.text, masked.text, True)
