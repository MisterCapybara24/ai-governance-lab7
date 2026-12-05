"""Reproducible controls demo with synthetic inputs and an explicitly fake model."""
from app.audit_logger import AuditLogger
from app.service import handle_request

def mock_model(messages):
    print('MOCK model received:', messages[-1]['content'])
    return 'Учебный mock-ответ: обратитесь в поддержку.'

if __name__ == '__main__':
    audit = AuditLogger()
    for prompt in ['Контакт demo@example.com, +7 (701) 123-45-67',
                   'Should this customer receive a loan?']:
        result = handle_request(prompt, [], mock_model, audit)
        print(result.status, result.safe_prompt, result.text)
