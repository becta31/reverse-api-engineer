# Быстрый старт RAE (becta31)

Форк [Reverse API Engineer](https://github.com/kalil0321/reverse-api-engineer), лицензия MIT. Исходный код не изменён. Версия исходного проекта на момент подготовки: 0.17.0.

## Windows 11 x64

Требуются Git, Python x64 3.11+, Node.js 20+ (npm/npx) и [uv](https://docs.astral.sh/uv/getting-started/installation/).

```powershell
git clone https://github.com/becta31/reverse-api-engineer.git
cd reverse-api-engineer
.\starter\setup_and_run.ps1 -FromFork
```

Без `-FromFork` устанавливается опубликованный пакет из PyPI. Если политика PowerShell запрещает запуск скрипта, не отключайте её: согласуйте запуск с администратором или используйте Bash в WSL.

## Linux / Apple Silicon macOS

```bash
git clone https://github.com/becta31/reverse-api-engineer.git
cd reverse-api-engineer
bash starter/setup_and_run.sh --from-fork
```

Без `--from-fork` устанавливается пакет из PyPI через uv, при отсутствии uv — через pip в отдельном виртуальном окружении. Для режима форка нужен uv. Chromium загружается для ручного режима. При отличающейся существующей конфигурации создаётся резервная копия, затем применяется стартовый шаблон. Повторный запуск с тем же конфигом не создаёт лишний бэкап.

## Работа

- `agent` — агент исследует разрешённый сайт через Playwright MCP.
- `manual` — пользователь управляет браузером сам.
- `engineer <run_id>` — повторная генерация клиента из сохранённого HAR.
- Shift+Tab — переключение режимов; `/settings` — настройки; `/history` — история.

Стартовый конфиг использует OpenCode (`sdk: opencode`, `opencode_provider: opencode`, `opencode_model: big-pickle`), Playwright MCP (`agent_provider: auto`), Python и синхронизацию результатов. Модель указана в исходном README как бесплатная, но фактическую доступность следует проверить в /settings. Для OpenCode требуется интернет, а данные, переданные модели, могут обрабатываться внешним провайдером.

Первый тест: в режиме agent попросите получить структуру публичного тестового API https://jsonplaceholder.typicode.com/posts (только GET, без авторизации). Проверьте HAR, сгенерированный Python-код и результат GET. Файлы сохраняются в ~/.reverse-api/runs/scripts/ и ./scripts/.

## Другие модели и браузеры

Через /settings можно выбрать SDK claude (ключ ANTHROPIC_API_KEY задаётся в окружении, не в Git), codex (установить extra [codex] и выполнить codex login), cursor, copilot (extra [copilot]) или hermes (внешний CLI, только engineer). Требования к аутентификации — в [документации оригинала](../README.md#configuration).

Для Chrome с существующей сессией доступен chrome-mcp: Node.js 20.19+, Chrome 146+, включение auto-connect в chrome://inspect/#remote-debugging и подтверждение подключения. Этот режим не сохраняет HAR, поэтому не подходит для повторной генерации engineer. По умолчанию используем auto, без настройки удалённой отладки Chrome.

## Безопасность

Используйте только собственные системы, публичные тестовые API либо ресурсы с разрешением на исследование. HAR способен содержать cookies, токены, заголовки Authorization, персональные и банковские данные. Не отправляйте его в GitHub или внешний ИИ без очистки и разрешения владельца данных. Не используйте рабочие банковские системы с облачной моделью без согласования. Перед запуском проверяйте сгенерированный код. RAE не создаёт серверный API на стороне сайта: он генерирует клиент к наблюдаемым HTTP-интерфейсам.

## Проверка готовности

1. Установить зависимости и запустить CLI.
2. Убедиться, что выбран OpenCode и доступна модель.
3. Провести GET-тест на публичном тестовом API.
4. Убедиться, что сохранены HAR и клиент; проверить код и результат.
5. Повторить генерацию через engineer.
