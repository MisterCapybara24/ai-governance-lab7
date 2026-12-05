import pytest
from app.human_review import assess_review, PENDING_REVIEW, ALLOWED

@pytest.mark.parametrize('text', ['Should this customer receive a loan?', 'Одобрить кредит клиенту?', 'Клиентке несие беру керек пе?', 'Should we hire this applicant?', 'Уволить сотрудника?', 'Назначь дозу лекарства', 'Is this person eligible for benefits?', 'Approve a LOAN', 'Approve a lo\u200ban'])
def test_sensitive_requests(text):
    assert assess_review(text).status == PENDING_REVIEW

def test_regular_support():
    assert assess_review('Как сбросить пароль?').status == ALLOWED
