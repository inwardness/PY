#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import configparser
from pathlib import Path

print("=" * 60)
print("🔧 ТЕСТОВЫЙ ЗАПУСК")
print("=" * 60)

# 1. Проверяем текущую директорию
print(f"📂 Текущая директория: {os.getcwd()}")

# 2. Проверяем наличие settings.ini
if os.path.exists('settings.ini'):
    print("✅ settings.ini найден")
    with open('settings.ini', 'r') as f:
        print("   Содержимое:")
        for line in f.readlines()[:5]:
            print(f"   {line.rstrip()}")
else:
    print("❌ settings.ini НЕ найден")

# 3. Проверяем config_loader.py
if os.path.exists('config_loader.py'):
    print("✅ config_loader.py найден")
else:
    print("❌ config_loader.py НЕ найден")

# 4. Пробуем загрузить конфиг
try:
    from config_loader import load_config
    config = load_config('settings.ini')
    print(f"✅ Конфиг загружен: {config['data_path']}")
except Exception as e:
    print(f"❌ Ошибка загрузки конфига: {e}")

# 5. Проверяем scan_logs.py
if os.path.exists('scan_logs.py'):
    print("✅ scan_logs.py найден")
else:
    print("❌ scan_logs.py НЕ найден")

print("=" * 60)