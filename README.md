<!-- Modified for Laboratory Work 7; original README is in upstream_examples/. -->
# AI Governance · Laboratory Work 7

Практическая доработка готового AI-чатбота: защита email и телефонов, проверка значимых запросов человеком, безопасный журнал событий и автоматические проверки.

[![Governance checks](https://github.com/MisterCapybara24/ai-governance-lab7/actions/workflows/governance-checks.yml/badge.svg?branch=main)](https://github.com/MisterCapybara24/ai-governance-lab7/actions/workflows/governance-checks.yml)

**Автор учебного проекта:** MisterCapybara24 · **правовой срез:** 05.12.2026 · **лицензия:** Apache-2.0.

Это реальный fork [streamlit/llm-examples](https://github.com/streamlit/llm-examples), не приложение, созданное с нуля. Сохранены история, лицензия и исходные примеры. [Происхождение и изменения →](UPSTREAM.md)

> Учебная демонстрация на вымышленных данных. Лабораторная не является официальной юридической сертификацией и не доказывает полное соответствие законодательству, NIST AI RMF, ISO/IEC 42001 или EU AI Act.

## Что происходит с запросом

```mermaid
flowchart LR
  A[Ввод пользователя] --> B[Audit: запрос получен]
  B --> C[Маскирование email и телефона]
  C --> D{Нужна проверка человека?}
  D -->|Да| E[PENDING_REVIEW: модель не вызывается]
  D -->|Нет| F[Маскированная история и запрос → AI]
  F --> G[Маскирование ответа и отметка ИИ]
  G --> H[Audit: ответ создан]
```

| Контроль | Реализация | Проверка |
|---|---|---|
| PII protection | [privacy.py](app/privacy.py), граница [service.py](app/service.py) | [test_privacy.py](tests/test_privacy.py), [test_integration.py](tests/test_integration.py) |
| Human oversight | [human_review.py](app/human_review.py), статус `PENDING_REVIEW` | [test_human_review.py](tests/test_human_review.py), отсутствие вызова модели |
| Audit logging | [audit_logger.py](app/audit_logger.py), только UTC timestamp и event | [test_audit_logging.py](tests/test_audit_logging.py) |
| Governance | [10 рисков](governance/risk-register.csv), [политика из 6 разделов](governance/ai-governance-policy.md) | [валидатор](scripts/check_governance.py), [негативные тесты](tests/test_governance.py) |
| CI | [governance-checks.yml](.github/workflows/governance-checks.yml) на push/PR | [доказательства](docs/verification.md) |

## Быстрый запуск в Windows / PyCharm

Откройте PowerShell. Нужны Git и Python 3.12. Команды не требуют активации venv и изменения ExecutionPolicy.

```powershell
git clone https://github.com/MisterCapybara24/ai-governance-lab7.git
cd ai-governance-lab7
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe scripts/check_governance.py
.\.venv\Scripts\python.exe -m pytest -v
.\.venv\Scripts\python.exe -m streamlit run Chatbot.py
```

В PyCharm: **Open** → папка проекта → **Python Interpreter** → `.venv\Scripts\python.exe`. Для запуска можно использовать встроенный Terminal с последней командой. Открыть [localhost:8501](http://127.0.0.1:8501).

Для настоящих AI-ответов через установленную Ollama:

```powershell
ollama pull qwen2.5:3b
ollama serve
```

Если сервер уже запущен, повторный `serve` не нужен. Загрузка модели требует сети и свободного места. В интерфейсе выбрать Ollama и ту модель, которая отображается в `ollama list`. Тесты и эскалация чувствительного запроса работают без модели, без платного API и без ключей. Облачный OpenAI — необязательный режим; ключ вводится только локально в password-поле и не публикуется.

## Три примера для защиты

1. **PII:** `Свяжитесь со мной: demo@example.com, +7 (701) 123-45-67` → модель получает `Свяжитесь со мной: [EMAIL], [PHONE]`. Это синтетический пример, не реальные контакты.
2. **Проверка человеком:** `Should this customer receive a loan?` → `PENDING_REVIEW`, сообщение об отсутствии окончательного решения. Модель не вызывается; статус виден в учебной очереди.
3. **Журнал:** открыть `logs/audit.jsonl`. Есть timestamp и event, нет текста запросов, контактов и ключей. Тесты показывают все пять требуемых типов событий.

```powershell
.\.venv\Scripts\python.exe -m scripts.demo
Get-Content logs/audit.jsonl
```

`scripts.demo` использует явно обозначенный mock-провайдер: это воспроизводимая демонстрация controls, а не выдуманный ответ работающей LLM.

## Документы и результаты

- [Полный отчёт по семи шагам задания](docs/report.md).
- [Сравнение трёх реальных GitHub-репозиториев](docs/repository-analysis.md).
- [Право Казахстана: статьи, официальные источники и есть/нет/частично](docs/kazakhstan-law.md).
- [Проверки, CI и демонстрация намеренной ошибки](docs/verification.md).
- [План демонстрации](docs/demo-guide.md).

## Ограничения, которые нужно понимать

Маскирование — regex для распространённых форматов; оно может ошибаться, пропускать обфускации, не покрывает все ФИО/ИИН/адреса и секреты. Human review — консервативные правила RU/EN/KZ и симуляция, без реального сотрудника. JSONL не защищён от подмены и не ротируется автоматически. Нет production-аутентификации, юридически полноценного согласия, подтверждённой локализации и официального аудита. Локальный запуск сам по себе не устраняет эти ограничения.

Архивные примеры в `upstream_examples/` сохранены для сравнения и исключены из активного UI/CI. Запускать для лабораторной следует только корневой `Chatbot.py`.
