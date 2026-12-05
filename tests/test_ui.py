from unittest.mock import patch
from streamlit.testing.v1 import AppTest

def test_streamlit_review_and_privacy(tmp_path, monkeypatch):
    monkeypatch.setenv('AUDIT_LOG_PATH', str(tmp_path / 'audit.jsonl'))
    at = AppTest.from_file('Chatbot.py').run()
    assert not at.exception
    at.checkbox[0].check().run()
    with patch('openai.resources.chat.Completions.create') as create:
        at.chat_input[0].set_value('Одобрить кредит? a@example.com +77011234567').run()
        create.assert_not_called()
    assert not at.exception
    assert any('PENDING_REVIEW' in m.value for m in at.markdown)
    assert any('[EMAIL]' in m.value and '[PHONE]' in m.value for m in at.markdown)
    assert at.session_state['reviews'][0]['status'] == 'PENDING_REVIEW'

def test_streamlit_model_boundary(tmp_path, monkeypatch):
    from types import SimpleNamespace
    monkeypatch.setenv('AUDIT_LOG_PATH', str(tmp_path / 'audit.jsonl'))
    at = AppTest.from_file('Chatbot.py').run()
    at.checkbox[0].check().run()
    with patch('openai.resources.chat.Completions.create') as create:
        create.return_value = SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content='Здравствуйте'))])
        at.chat_input[0].set_value('Контакт a@example.com +77011234567').run()
        assert create.call_count == 1
        sent = str(create.call_args.kwargs['messages'])
        assert 'a@example.com' not in sent and '77011234567' not in sent
    assert not at.exception
    assert 'Ответ ИИ' in at.session_state['messages'][-1]['content']
