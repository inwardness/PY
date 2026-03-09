#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import PyInstaller.__main__
import os
import shutil
import sys
import platform
from pathlib import Path

print("=" * 60)
print("🔧 СБОРКА EXE ДЛЯ WINDOWS")
print("=" * 60)

# Получаем абсолютный путь к текущей директории
BASE_DIR = Path(__file__).parent.absolute()
SRC_DIR = BASE_DIR / "src"
DIST_DIR = BASE_DIR / "dist"
BUILD_DIR = BASE_DIR / "build_exe"

print(f"📂 Базовая директория: {BASE_DIR}")
print(f"📂 Директория исходников: {SRC_DIR}")

# Определяем разделитель для путей
if platform.system() == 'Windows':
    SEP = ';'
else:
    SEP = ':'  # Для Linux и MacOS

print(f"📌 Используем разделитель: '{SEP}' (ОС: {platform.system()})")

# Проверяем наличие исходников
if not SRC_DIR.exists():
    print(f"❌ Папка src/ не найдена по пути: {SRC_DIR}")
    print("   Создайте папку src/ и поместите туда файлы:")
    print("   - config_loader.py")
    print("   - extract_gps.py")
    print("   - scan_logs.py")
    print("   - settings.ini")
    sys.exit(1)

# Проверяем наличие необходимых файлов
required_files = ['config_loader.py', 'extract_gps.py', 'scan_logs.py', 'settings.ini']
missing_files = []
for file in required_files:
    if not (SRC_DIR / file).exists():
        missing_files.append(file)

if missing_files:
    print(f"❌ Отсутствуют файлы в {SRC_DIR}:")
    for file in missing_files:
        print(f"   - {file}")
    sys.exit(1)

print("✅ Все необходимые файлы найдены")

# Очищаем предыдущие сборки
if BUILD_DIR.exists():
    print("🧹 Очищаем временные файлы...")
    shutil.rmtree(BUILD_DIR)
if DIST_DIR.exists():
    shutil.rmtree(DIST_DIR)

# Создаем папки
DIST_DIR.mkdir(exist_ok=True)
BUILD_DIR.mkdir(exist_ok=True)

# Список файлов для сборки
scripts = [
    ('scan_logs.py', 'Сканирование логов'),
    ('extract_gps.py', 'Извлечение GPS')
]

for script, description in scripts:
    print(f"\n📦 Собираем {script}...")
    print(f"   {description}")
    
    script_path = SRC_DIR / script
    
    # Формируем пути для добавления файлов
    config_loader_path = SRC_DIR / 'config_loader.py'
    settings_ini_path = SRC_DIR / 'settings.ini'
    
    # Создаем временную копию файлов в текущей директории
    # (иногда так проще для PyInstaller)
    temp_config = BASE_DIR / 'config_loader.py'
    temp_settings = BASE_DIR / 'settings.ini'
    
    shutil.copy2(config_loader_path, temp_config)
    shutil.copy2(settings_ini_path, temp_settings)
    
    # Формируем аргументы
    args = [
        str(script_path),
        '--onefile',
        '--console',
        '--name', f'{script[:-3]}',
        '--add-data', f'{temp_config}{SEP}.',
        '--add-data', f'{temp_settings}{SEP}.',
        '--distpath', str(DIST_DIR),
        '--workpath', str(BUILD_DIR / script[:-3]),
        '--specpath', str(BUILD_DIR),
        '--clean',
        '--noconfirm',
    ]
    
    # Для Windows добавляем запрос прав администратора
    if platform.system() == 'Windows':
        args.append('--uac-admin')
    
    # Запускаем PyInstaller
    try:
        PyInstaller.__main__.run(args)
        print(f"   ✅ {script} собран успешно")
    except Exception as e:
        print(f"   ❌ Ошибка при сборке {script}: {e}")
    finally:
        # Удаляем временные файлы
        if temp_config.exists():
            temp_config.unlink()
        if temp_settings.exists():
            temp_settings.unlink()

# Копируем оригинальный settings.ini в папку с exe
shutil.copy2(SRC_DIR / 'settings.ini', DIST_DIR / 'settings.ini')
print(f"\n✅ settings.ini скопирован в {DIST_DIR}")

# Создаем пример settings.ini для пользователя
example_ini = DIST_DIR / 'settings_example.ini'
with open(example_ini, 'w', encoding='utf-8') as f:
    f.write("""[DEFAULT]
# Путь к данным на Windows (обязательно измените!)
data_path = D:/DCCDATA/Belorusneft_UPSR/Malodushinsko_Zolotuchinskaya

# Настройки парсинга
date_format = %Y-%m-%d
log_file = DIGISOLO.LOG

# Выходные директории
output_dir = ./output
""")
print(f"✅ Пример конфига создан: {example_ini}")

# Создаем батник для запуска
bat_content = """@echo off
echo ========================================
echo    GPS LOG PARSER для Windows
echo ========================================
echo.
echo Доступные команды:
echo   scan_logs.exe 2025-09-01 2026-01-01
echo   extract_gps.exe log_index_2025-09-01_2026-01-01.csv 2025-09-01 2026-01-01
echo.
echo Пример: scan_logs.exe 2025-09-01 2026-01-01
echo.
cmd /k
"""

with open(DIST_DIR / 'run_me.bat', 'w', encoding='utf-8') as f:
    f.write(bat_content)
print(f"✅ run_me.bat создан")

# Создаем README для Windows
readme = DIST_DIR / 'README.txt'
with open(readme, 'w', encoding='utf-8') as f:
    f.write("""GPS LOG PARSER для Windows
===========================

УСТАНОВКА:
1. Распакуйте все файлы в одну папку
2. Отредактируйте settings.ini (укажите путь к вашим данным)

НАСТРОЙКА settings.ini:
- data_path = D:/DCCDATA/Belorusneft_UPSR/Malodushinsko_Zolotuchinskaya
  (измените на ваш реальный путь)

ИСПОЛЬЗОВАНИЕ:
1. Запустите run_me.bat
2. Введите команды:

   scan_logs.exe 2025-09-01 2026-01-01
   extract_gps.exe log_index_2025-09-01_2026-01-01.csv 2025-09-01 2026-01-01

РЕЗУЛЬТАТЫ:
- Все файлы сохраняются в папке output/

ВОПРОСЫ:
- Если пути с русскими буквами - используйте английские названия папок
""")
print(f"✅ README.txt создан")

print("\n" + "=" * 60)
print("✅ СБОРКА ЗАВЕРШЕНА!")
print("=" * 60)
print(f"📁 Файлы в папке: {DIST_DIR}")
print("\n   Содержимое:")
if DIST_DIR.exists():
    for file in sorted(DIST_DIR.iterdir()):
        size = file.stat().st_size / (1024*1024)  # в МБ
        print(f"   - {file.name} ({size:.1f} МБ)")