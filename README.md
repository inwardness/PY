# GPS Log Parser

## Установка
```bash
pip install -r requirements.txt

# Сканирование и создание индекса
python scan_logs.py 2025-09-01 2026-01-01

# Извлечение GPS данных
python extract_gps.py log_index_2025-09-01_2026-01-01.csv 2025-09-01 2026-01-01