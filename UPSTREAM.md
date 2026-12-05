# Происхождение и изменения

Реальный upstream: https://github.com/streamlit/llm-examples

Базовый commit: `7cf260745675e41f92e7436d3777aafdab9dad9f`.

Форк: https://github.com/MisterCapybara24/ai-governance-lab7

Лицензия Apache-2.0 сохранена в `LICENSE`. История upstream сохранена. Это модификация готового приложения, а не вновь созданный чатбот: сохранены Streamlit-интерфейс, sidebar, chat input, session history и вызов OpenAI-совместимого chat completions API.

Изменён `Chatbot.py`: модель вызывается через `app/service.py`, добавлены маскирование, контроль значимых решений, уведомления, локальная Ollama и безопасный журнал. Изменены зависимости, README и CI для выбранного сценария. В изменённых исходниках есть отметки о доработке.

Прежние README, requirements, app_test, workflow и дополнительные страницы перенесены без изменения в `upstream_examples/`. Это архив для сравнения, а не набор защищённых точек входа. Он не подключается Streamlit автоматически. Активные tests проверяют модифицированный чатбот.

Сравнение исходного и доработанного кода:

```powershell
git diff 7cf260745675e41f92e7436d3777aafdab9dad9f main -- Chatbot.py app tests governance .github
```

См. [анализ трёх репозиториев](docs/repository-analysis.md) и [правовую матрицу](docs/kazakhstan-law.md).
