#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import configparser
from pathlib import Path

def load_config(config_file='settings.ini'):
    """Загружает конфигурацию из settings.ini"""
    config = configparser.ConfigParser()
    
    # Проверяем существование файла
    if not os.path.exists(config_file):
        print(f"❌ Файл конфигурации {config_file} не найден!")
        print("   Создайте файл settings.ini на основе примера:")
        print("""
[DEFAULT]
# Корневой путь к данным
data_path = /mnt/work/DCCDATA/Belorusneft_UPSR/Malodushinsko_Zolotuchinskaya

# Настройки парсинга
date_format = %Y-%m-%d
log_file = DIGISOLO.LOG

# Выходные директории (относительные)
output_dir = ./output
        """)
        sys.exit(1)
    
    config.read(config_file, encoding='utf-8')
    
    # Получаем путь к данным
    data_path = config.get('DEFAULT', 'data_path', fallback=None)
    
    if not data_path:
        print("❌ В settings.ini не указан data_path!")
        sys.exit(1)
    
    # Проверяем существование пути
    if not os.path.exists(data_path):
        print(f"⚠️  Предупреждение: путь {data_path} не существует!")
        print(f"   Текущая ОС: {sys.platform}")
        print(f"   Текущая директория: {os.getcwd()}")
        
        # Пробуем альтернативные пути для Windows
        if sys.platform == 'win32':
            # Пробуем заменить /mnt/work/ на D:/
            alt_path = data_path.replace('/mnt/work/', 'D:/')
            if os.path.exists(alt_path):
                print(f"✅ Найден альтернативный путь: {alt_path}")
                data_path = alt_path
    
    return {
        'data_path': data_path,
        'date_format': config.get('DEFAULT', 'date_format', fallback='%Y-%m-%d'),
        'log_file': config.get('DEFAULT', 'log_file', fallback='DIGISOLO.LOG'),
        'output_dir': config.get('DEFAULT', 'output_dir', fallback='./output')
    }

def ensure_output_dir(output_dir):
    """Создает выходную директорию если её нет"""
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    return output_path

if __name__ == '__main__':
    # Тест загрузки
    config = load_config()
    print("✅ Конфиг загружен успешно!")
    print(f"   data_path: {config['data_path']}")
    print(f"   output_dir: {config['output_dir']}")