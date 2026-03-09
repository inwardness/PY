#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import csv
import re
from datetime import datetime
from pathlib import Path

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
        print(f"    Ошибка чтения {log_path}: {e}")
        return None, None, 0

def scan_sensor_directory(sensor_path, sensor_id, start_date, end_date):
    """Сканирует директорию датчика и берет ТОЛЬКО ПОСЛЕДНИЙ лог"""
    start = datetime.strptime(start_date, '%Y-%m-%d')
    end = datetime.strptime(end_date, '%Y-%m-%d')
    
    # Находим все установки
    installs = []
    for item in os.listdir(sensor_path):
        item_path = os.path.join(sensor_path, item)
        if os.path.isdir(item_path) and re.match(r'^\d{14}$', item):
            log_file = os.path.join(item_path, 'DIGISOLO.LOG')
            if os.path.exists(log_file):
                # Преобразуем имя папки в дату для сортировки
                dir_date = datetime.strptime(item[:8], '%Y%m%d')
                installs.append((dir_date, item, log_file))
    
    if not installs:
        return []
    
    # Сортируем по дате установки и берем последнюю
    installs.sort(key=lambda x: x[0])
    last_install = installs[-1]
    dir_date, install_dir, log_file = last_install
    
    print(f"    Последняя установка: {install_dir}")
    
    # Получаем реальный диапазон данных в логе
    first_date_str, last_date_str, num_dates = get_log_date_range(log_file)
    
    if not first_date_str:
        print(f"      Не удалось определить даты в логе")
        return []
    
    first_date = datetime.strptime(first_date_str, '%Y-%m-%d')
    last_date = datetime.strptime(last_date_str, '%Y-%m-%d')
    
    # Проверяем пересечение с искомым периодом
    if last_date < start or first_date > end:
        print(f"      Данные {first_date_str}..{last_date_str} вне периода {start_date}..{end_date}")
        return []
    
    print(f"      Данные в логе: {first_date_str}..{last_date_str} ({num_dates} дней)")
    print(f"      Пересекается с периодом: ДА")
    
    return [{
        'sensor_id': sensor_id,
        'install_dir': install_dir,
        'log_path': log_file,
        'first_date': first_date_str,
        'last_date': last_date_str,
        'num_dates': num_dates,
        '覆盖范围': f"{first_date_str}..{last_date_str}"
    }]

def main():
    if len(sys.argv) < 4:
        print("Использование: python scan_logs.py <base_directory> <start_date> <end_date>")
        print("Пример: python scan_logs.py /mnt/work/DCCDATA/Belorusneft_UPSR/Malodushinsko_Zolotuchinskaya 2025-09-01 2026-01-01")
        return
    
    base_dir = sys.argv[1]
    start_date = sys.argv[2]
    end_date = sys.argv[3]
    
    print(f"Сканируем: {base_dir}")
    print(f"Период: {start_date} - {end_date}")
    print("=" * 80)
    print("Логика: для каждого датчика берем ТОЛЬКО ПОСЛЕДНИЙ лог-файл")
    print("=" * 80)
    
    all_results = []
    sensors_found = 0
    sensors_with_data = 0
    
    # Находим все директории датчиков (9 цифр)
    sensor_dirs = []
    for d in os.listdir(base_dir):
        d_path = os.path.join(base_dir, d)
        if os.path.isdir(d_path) and re.match(r'^\d{9}$', d):
            sensor_dirs.append(d)
    
    print(f"Найдено датчиков: {len(sensor_dirs)}")
    
    for i, sensor_id in enumerate(sorted(sensor_dirs), 1):
        sensor_path = os.path.join(base_dir, sensor_id)
        print(f"\n[{i}/{len(sensor_dirs)}] Датчик {sensor_id}")
        
        results = scan_sensor_directory(sensor_path, sensor_id, start_date, end_date)
        all_results.extend(results)
        
        if results:
            sensors_with_data += 1
        sensors_found += 1
    
    # Сортируем результаты по датчику
    all_results.sort(key=lambda x: x['sensor_id'])
    
    # Сохраняем результаты
    output_file = f'log_index_{start_date}_{end_date}.csv'
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['sensor_id', 'install_dir', 'log_path', 'first_date', 'last_date', 'days_in_log'])
        
        for r in all_results:
            writer.writerow([
                r['sensor_id'], 
                r['install_dir'], 
                r['log_path'], 
                r['first_date'], 
                r['last_date'],
                r['num_dates']
            ])
    
    print(f"\n" + "=" * 80)
    print(f"ИТОГИ:")
    print(f"  Всего датчиков: {sensors_found}")
    print(f"  Датчиков с данными за период: {sensors_with_data}")
    print(f"  Записей в индексе: {len(all_results)} (по одной на датчик)")
    print(f"Результат сохранен в {output_file}")
    
    # Покажем статистику
    if all_results:
        print(f"\nПервые 5 записей в индексе:")
        for r in all_results[:5]:
            print(f"  {r['sensor_id']}: {r['install_dir']} ({r['first_date']}..{r['last_date']})")

if __name__ == '__main__':
    main()