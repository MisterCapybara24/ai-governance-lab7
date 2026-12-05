import pytest
from app.privacy import mask_pii

@pytest.mark.parametrize('value', ['john@example.com', 'a.b+tag@example.co.uk', 'тест@example.kz'])
def test_email(value):
    result = mask_pii('Contact: ' + value)
    assert result.text == 'Contact: [EMAIL]'
    assert result.emails == 1

@pytest.mark.parametrize('value', ['+123456789', '+7 (701) 123-45-67', '8 701 123 45 67', '87011234567', '+1-202-555-0123'])
def test_phone(value):
    assert mask_pii('Call ' + value + '.').text == 'Call [PHONE].'

def test_multiple_and_idempotent():
    safe = mask_pii('a@example.com; b@example.kz; +77011234567; +77017654321')
    assert (safe.emails, safe.phones) == (2, 2)
    assert mask_pii(safe.text).text == safe.text

def test_normal_text_and_short_numbers():
    assert mask_pii('Заказ 123, цена 5000 тенге').text == 'Заказ 123, цена 5000 тенге'

def test_invalid_type():
    with pytest.raises(TypeError):
        mask_pii(None)
