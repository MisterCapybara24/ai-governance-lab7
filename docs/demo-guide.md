# Демонстрация за 5–7 минут

1. Открыть [upstream Chatbot.py](https://github.com/streamlit/llm-examples/blob/7cf260745675e41f92e7436d3777aafdab9dad9f/Chatbot.py) и [fork](https://github.com/MisterCapybara24/ai-governance-lab7). Показать надпись `forked from` и `UPSTREAM.md`. Объяснить исходную передачу всего `session_state.messages`.
2. Открыть `governance/risk-register.csv`: десять рисков, семь колонок. High не означает юридически присвоенную высокую категорию системы.
3. Запустить тесты и `python -m scripts.demo`. Показать `[EMAIL]` и `[PHONE]` на границе mock-модели. Для настоящего ответа запустить Ollama и чатбот; не выдавать mock за реальную генерацию.
4. Ввести `Одобрить кредит клиенту?`. Показать `PENDING_REVIEW` и очередь. В тесте `test_review_never_calls_model` показать `assert_not_called()`.
5. Открыть `logs/audit.jsonl`: только тип события и UTC-время. Показать пять обязательных событий через тесты или demo.
6. Открыть успешный запуск GitHub Actions на `main`, затем ожидаемо падающий запуск на `demo/failing-governance-test`. Показать именно assertion failure, а не сбой скачивания зависимостей. Сломанная ветка не сливается в main.
7. Завершить правовой матрицей: закон об ИИ уже действует; «Об информатизации» изменён в 2026 году; NIST доброволен; тесты не являются сертификацией.

## Как воспроизвести ожидаемую ошибку локально

В чистой рабочей копии:

```powershell
git fetch origin
git switch demo/failing-governance-test
.\.venv\Scripts\python.exe -m pytest tests/test_intentional_failure.py -v
git switch main
.\.venv\Scripts\python.exe -m pytest -v
```

Первая проверка должна завершиться с кодом 1, потому что специально неверно ожидает отсутствие маскирования email. Это контролируемая демонстрация работы CI, а не дефект основной ветки.
