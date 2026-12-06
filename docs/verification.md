# Проверка реализации

Фактическая дата проверок: **06.12.2026**. Правовой срез: **05.12.2026**.

## Уже выполнено локально

- Прочитаны и визуально сверены все 6 страниц оригинального PDF.
- `python scripts/check_governance.py`: код 0, обе обязательные структуры прошли проверку.
- `python -m scripts.demo`: показаны `[EMAIL]`, `[PHONE]` и `PENDING_REVIEW`; используется явно обозначенный mock модели.
- `python -m compileall`: код 0 для app, tests, scripts и Chatbot.py.

## Результаты pytest и GitHub Actions

Локально Windows / Python 3.12: **37 passed in 5.39s**, exit 0. [Stdout](../evidence/local-tests.txt), [JUnit](../evidence/local-junit.xml). В публичном stdout абсолютный путь заменён на `<PROJECT>`.

| Ветка / commit | Реальный запуск | Результат |
|---|---|---|
| main / `0a1f24ed53774aea0c4fa830b7c7c13132505ec4` | [#3, run 47621796292](https://github.com/MisterCapybara24/ai-governance-lab7/actions/runs/47621796292) | **success**, 37 passed in 1.13s; governance-файлы OK |
| demo/failing-governance-test / `b18da5d78b400617d898243d15b31af73c86d9cd` | [#4, run 47621806357](https://github.com/MisterCapybara24/ai-governance-lab7/actions/runs/47621806357) | **failure**, 1 failed, 37 passed in 1.21s; exit 1 |

Отрицательная ветка содержит намеренно неправильный тест: ожидает исходный `demo@example.com`, а корректная функция возвращает `[EMAIL]`. Причина падения — AssertionError, не установка зависимостей. Ветка **не предназначена для merge в main**. JUnit artifact сохранён в обоих запусках. Локально этот тест также выполнен в отдельном worktree: 1 failed, exit 1; main не изменена этим тестом.

[Успешный лог](../evidence/success-ci.log), [лог ошибки](../evidence/expected-failure-ci.log). Это извлечения из фактических логов API, без установочного вывода. Статусы дополнительно подтверждены браузером; настоящие скриншоты от 06.12.2026:

![Main: success](../evidence/ci-success.jpg)

![Demo: failure](../evidence/ci-expected-failure.jpg)

![Намеренный AssertionError](../evidence/ci-failure-assertion.jpg)

## Предел проверки

Проверены unit-, integration- и Streamlit UI-тесты. На границе модели использованы mock/spy: они подтверждают обработку аргументов до AI и отсутствие вызова при PENDING_REVIEW. Живой ответ Ollama/облачного API не проверялся: установленная модель не обнаружена. Эти результаты не являются оценкой самой LLM или юридической сертификацией.

GitHub показал предупреждение об устаревшей Node.js-базе используемых Actions; оно не являлось причиной падения теста.
