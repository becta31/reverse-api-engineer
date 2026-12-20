# Price Monitor — MVP

Локальное хранилище истории цен из ручного ввода в CSV или разрешённых товарных выгрузок. Прямого подключения к Ozon пока нет: пользовательское соглашение ограничивает парсинг и обратный инжиниринг, а Seller API предназначен для продавцов. Используйте данные, которые вам разрешено получать и обрабатывать.

## Запуск (Python 3.11+)

Из корня репозитория:

```powershell
python price_monitor/monitor.py --db demo-prices.sqlite3 import price_monitor/demo.csv
python price_monitor/monitor.py --db demo-prices.sqlite3 search "Michelin"
python price_monitor/monitor.py --db demo-prices.sqlite3 history ozon DEMO-001
python -m unittest discover -s price_monitor -v
```

Демонстрационные цены вымышлены. Не импортируйте demo.csv в рабочую БД.

Без --db используется ~/.reverse-api/prices.sqlite3. Внешние зависимости не требуются. Поля CSV: marketplace, sku, name, region, seller, price_type (regular/card/promotion), price_rub (RUB за единицу, положительное число), url (HTTPS), observed_at (ISO 8601 с часовым поясом). Поиск работает по уже импортированным данным, не по каталогу сайта. Цена с картой хранится отдельно от обычной.

Следующий этап — адаптер разрешённого источника актуальных розничных цен и планировщик. После подключения нужно проверить цену, регион, продавца, наличие и время обновления по карточке товара.
