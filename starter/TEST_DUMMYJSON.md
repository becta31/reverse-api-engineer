# Проверка RAE — DummyJSON, 20.12.2026

Цель: получить два тестовых товара, сгенерировать Python-клиент, проверить HAR.

- RAE 0.17.0 установлен из PyPI; Python 3.12.16; Node.js 24.24.0.
- GET https://dummyjson.com/products?limit=2: веб-инструмент вернул JSON, total=194, id=1 price=9.99, id=2 price=19.99. Прямой запрос из среды выполнения вернул HTTP 403. Это разные способы доступа; веб-ответ не доказывает доступность из RAE.
- agent --headless --dry-run: status=ok, auto / opencode / big-pickle; предупреждение OPENCODE_API_KEY not set.
- Реальный запуск dd6b855a0606: ImportError SOCKS proxy requires socksio. В локальное окружение установлен socksio 1.0.0, настройки прокси не изменялись.
- Повторный запуск fa55360509ce: OpenCode v1.19.6 запущен, сессия создана. Провайдер отклонил запрос: Free usage exceeded, subscribe to Go. status=error, error_kind=engine_failure; har_path=null, script_path=null.
- Клиент не сгенерирован, HAR отсутствует, интеграция с базой цен не проверена. Тестовые цены не внесены в рублёвую рабочую БД.

Следующий шаг: выбрать доступный SDK/модель (например, Codex после входа в собственную учётную запись) и повторить запуск в среде с разрешённым доступом к тестовому API. Платная подписка не оформлялась.
