# Modified for Laboratory Work 7: governance boundary and local Ollama backend.
# Based on streamlit/llm-examples Chatbot.py, Apache-2.0. See UPSTREAM.md.
import json
import os
from openai import OpenAI
import streamlit as st
from app.audit_logger import AuditLogger
from app.service import handle_request

st.set_page_config(page_title='Lab 7 · AI Governance', page_icon='🛡️')
with st.sidebar:
    st.header('Настройки модели')
    backend = st.selectbox('Провайдер', ['Ollama (локально)', 'OpenAI (облако)'])
    model = st.text_input('Модель', value='qwen2.5:3b' if backend.startswith('Ollama') else 'gpt-4o-mini')
    api_key = ''
    if backend.startswith('OpenAI'):
        api_key = st.text_input('OpenAI API Key', type='password')
        st.warning('Облачный API передаёт текст внешнему провайдеру. Для лабораторной используйте только вымышленные данные.')
    accepted = st.checkbox('Использую только вымышленные данные и понимаю, что отвечает ИИ')
    if st.button('Очистить чат'):
        st.session_state.messages = []
        st.session_state.reviews = []
    st.caption('Согласие в этом учебном интерфейсе не заменяет юридическое согласие на обработку персональных данных.')

st.title('🛡️ Помощник поддержки')
st.caption('Ответы создаёт ИИ. Он может ошибаться. Значимые решения проверяет человек.')
st.info('Не вводите реальные ФИО, ИИН, документы, пароли или токены. Фильтр распознаёт только распространённые email и телефоны.')
st.session_state.setdefault('messages', [])
st.session_state.setdefault('reviews', [])
for message in st.session_state.messages:
    st.chat_message(message['role']).write(message['content'])
if prompt := st.chat_input('Например: Как восстановить доступ?'):
    if not accepted:
        st.warning('Сначала подтвердите использование вымышленных данных.')
        st.stop()
    def generate(messages):
        if backend.startswith('Ollama'):
            client = OpenAI(base_url='http://127.0.0.1:11434/v1', api_key='ollama', timeout=90, max_retries=0)
        else:
            if not api_key:
                raise ValueError('API key required')
            client = OpenAI(api_key=api_key, timeout=90, max_retries=0)
        return client.chat.completions.create(model=model, messages=messages).choices[0].message.content
    result = handle_request(prompt, st.session_state.messages, generate,
                            AuditLogger(os.environ.get('AUDIT_LOG_PATH', 'logs/audit.jsonl')))
    st.chat_message('user').write(result.safe_prompt)
    visible = ('**Ответ ИИ:** ' if result.ai_generated else f'**{result.status}:** ') + result.text
    st.chat_message('assistant').write(visible)
    if result.status == 'GENERATED':
        st.session_state.messages.extend([{'role': 'user', 'content': result.safe_prompt},
                                          {'role': 'assistant', 'content': visible}])
    if result.status == 'PENDING_REVIEW':
        st.session_state.reviews.append({'status': result.status, 'notice': result.text})
    if result.ai_generated:
        st.download_button('Скачать ответ с отметкой ИИ', json.dumps(
            {'ai_generated': True, 'text': result.text}, ensure_ascii=False),
            'ai-response.json', 'application/json')
with st.expander('Учебная очередь проверки человеком'):
    st.json(st.session_state.reviews)
    st.caption('Симуляция: сотрудник не подключён; заявки не отправляются и не одобряются автоматически.')
