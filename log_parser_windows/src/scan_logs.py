#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import csv
import re
import configparser
from datetime import datetime
from pathlib import Path

# Добавляем импорт конфига
try:
    from config_loader import load_config, ensure_output_dir
except ImportError:
    # Если файл рядом
    sys.path.append(os.path.dirname(__file__))
    from config_loader import load_config, ensure_output_dir

def get_log_date_range(log_path):
    """Определяет реальный диапазон дат в лог-файле"""
    dates = set()
    
    try:
        with open(log_path, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                match = re.search(r'UTC Time = "(\d{4}/\d{2}/\d{2})', line)
                if match:
                    dates.add(match.group(1).replace('/', '-'))
        
        if dates:
            dates_list = sorted(dates)
            return dates_list[0], dates_list[-1], len(dates)
        else:
            return None, None, 0
            
    except Exception as e:
        print(f"    ⚠️ Ошибка чтения {log_path}: {e}")
        return None, None, 0

def scan_sensor_directory(sensor_path, sensor_id, start_date, end_date, log_filename='DIGISOLO.LOG'):
    """Сканирует директорию датчика и берет последний лог"""
    start = datetime.strptime(start_date, '%Y-%m-%d')
    end = datetime.strptime(end_date, '%Y-%m-%d')
    
    # Находим все установки
    installs = []
    try:
        for item in os.listdir(sensor_path):
            item_path = os.path.join(sensor_path, item)
            if os.path.isdir(item_path) and re.match(r'^\d{14}$', item):
                log_file = os.path.join(item_path, log_filename)
                if os.path.exists(log_file):
                    dir_date = datetime.strptime(item[:8], '%Y%m%d')
                    installs.append((dir_date, item, log_file))
    except PermissionError:
        print(f"    ⚠️ Нет доступа к {sensor_path}")
        return []
    
    if not installs:
        return []
    
    # Сортируем по дате установки и берем последнюю
    installs.sort(key=lambda x: x[0])
    last_install = installs[-1]
    dir_date, install_dir, log_file = last_install
    
    print(f"    📁 Последняя установка: {install_dir}")
    
    # Получаем реальный диапазон данных
    first_date_str, last_date_str, num_dates = get_log_date_range(log_file)
    
    if not first_date_str:
        print(f"      ❌ Не удалось определить даты в логе")
        return []
    
    first_date = datetime.strptime(first_date_str, '%Y-%m-%d')
    last_date = datetime.strptime(last_date_str, '%Y-%m-%d')
    
    # Проверяем пересечение с искомым периодом
    if last_date < start or first_date > end:
        print(f"      ⏭️ Данные {first_date_str}..{last_date_str} вне периода {start_date}..{end_date}")
        return []
    
    print(f"      ✅ Данные в логе: {first_date_str}..{last_date_str} ({num_dates} дней)")
    print(f"      ✅ Пересекается с периодом: ДА")
    
    return [{
        'sensor_id': sensor_id,
        'install_dir': install_dir,
        'log_path': log_file,
        'first_date': first_date_str,
        'last_date': last_date_str,
        'num_dates': num_dates
    }]

def main():
    # Загружаем конфигурацию
    config = load_config('settings.ini')
    base_dir = config['data_path']
    log_filename = config['log_file']
    output_dir = ensure_output_dir(config['output_dir'])
    
    if len(sys.argv) < 3:
        print("Использование: python scan_logs.py <начало> <конец>")
        print("Пример: python scan_logs.py 2025-09-01 2026-01-01")
        print(f"\nПуть к данным берется из settings.ini: {base_dir}")
        return
    
    start_date = sys.argv[1]
    end_date = sys.argv[2]
    
    print("=" * 60)
    print(f"🔍 СКАНИРОВАНИЕ ЛОГОВ")
    print("=" * 60)
    print(f"📁 Путь к данным: {base_dir}")
    print(f"📅 Период: {start_date} - {end_date}")
    print(f"📄 Имя лог-файла: {log_filename}")
    print(f"💾 Результаты будут сохранены в: {output_dir}")
    print("=" * 60)
    
    # Проверяем существование базовой директории
    if not os.path.exists(base_dir):
        print(f"❌ Базовая директория не существует: {base_dir}")
        print("   Проверьте путь в settings.ini")
        return
    
    all_results = []
    sensors_found = 0
    sensors_with_data = 0
    
    # Находим все директории датчиков (9 цифр)
    sensor_dirs = []
    try:
        for d in os.listdir(base_dir):
            d_path = os.path.join(base_dir, d)
            if os.path.isdir(d_path) and re.match(r'^\d{9}$', d):
                sensor_dirs.append(d)
    except PermissionError:
        print(f"❌ Нет доступа к {base_dir}")
        return
    
    print(f"\n📊 Найдено датчиков: {len(sensor_dirs)}")
    
    for i, sensor_id in enumerate(sorted(sensor_dirs), 1):
        sensor_path = os.path.join(base_dir, sensor_id)
        print(f"\n[{i}/{len(sensor_dirs)}] Датчик {sensor_id}")
        
        results = scan_sensor_directory(sensor_path, sensor_id, start_date, end_date, log_filename)
        all_results.extend(results)
        
        if results:
            sensors_with_data += 1
        sensors_found += 1
    
    # Сортируем результаты
    all_results.sort(key=lambda x: x['sensor_id'])
    
    # Сохраняем результаты
    output_file = output_dir / f'log_index_{start_date}_{end_date}.csv'
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['sensor_id', 'install_dir', 'log_path', 'first_date', 'last_date', 'days_in_log'])
        
        for r in all_results:
            # Для Windows совместимости нормализуем путь
            log_path = str(Path(r['log_path']).resolve())
            writer.writerow([
                r['sensor_id'], 
                r['install_dir'], 
                log_path, 
                r['first_date'], 
                r['last_date'],
                r['num_dates']
            ])
    
    print(f"\n" + "=" * 60)
    print(f"📊 ИТОГИ:")
    print(f"  Всего датчиков: {sensors_found}")
    print(f"  Датчиков с данными за период: {sensors_with_data}")
    print(f"  Записей в индексе: {len(all_results)}")
    print(f"  Результат сохранен в: {output_file}")

if __name__ == '__main__':
    main()