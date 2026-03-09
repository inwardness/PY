#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import csv
import re
import sys
from datetime import datetime, timedelta

def extract_battery_from_file(log_path, sensor_id, start_date, end_date, result):
    """Читает файл и собирает все батарейные записи за нужные даты"""
    
    start = datetime.strptime(start_date, '%Y-%m-%d').date()
    end = datetime.strptime(end_date, '%Y-%m-%d').date()
    
    # Множество дат, которые еще нужно найти
    needed_dates = set()
    d = start
    while d <= end:
        needed_dates.add(d)
        d += timedelta(days=1)
    
    found = 0
    try:
        with open(log_path, 'r', encoding='utf-8', errors='ignore') as f:
            lines = f.readlines()
        
        i = 0
        while i < len(lines):
            line = lines[i].strip()
            
            # Ищем начало батарейного блока
            if re.match(r'^\[Battery\d{5}\]$', line):
                # Проверяем, что дальше есть строки
                if i + 2 < len(lines):
                    time_line = lines[i+1].strip()
                    volt_line = lines[i+2].strip()
                    
                    # Парсим дату и время
                    time_match = re.search(r'"(\d{4}/\d{2}/\d{2}),(\d{2}:\d{2}:\d{2})"', time_line)
                    volt_match = re.search(r'Voltage\s*=\s*([\d.]+)', volt_line)
                    
                    if time_match and volt_match:
                        date_str = time_match.group(1).replace('/', '-')
                        time_str = time_match.group(2)
                        voltage = float(volt_match.group(1))
                        
                        log_date = datetime.strptime(date_str, '%Y-%m-%d').date()
                        
                        if log_date in needed_dates:
                            found += 1
                            if date_str not in result:
                                result[date_str] = {}
                            result[date_str][sensor_id] = (time_str, voltage)
                            
                            # Удаляем найденную дату из списка нужных
                            needed_dates.remove(log_date)
                            
                            # Если все даты найдены, можно выходить, но продолжим для статистики
            i += 1
        
        return found
        
    except Exception as e:
        print(f"  Ошибка при чтении {log_path}: {e}")
        return 0

def main():
    if len(sys.argv) < 4:
        print("Использование: python extract_battery.py <индексный_файл> <начало> <конец>")
        print("Пример: python extract_battery.py log_index_filtered.csv 2026-01-18 2026-02-28")
        return
    
    index_file = sys.argv[1]
    start_date = sys.argv[2]
    end_date = sys.argv[3]
    
    print(f"Загружаем индекс из {index_file}")
    print(f"Диапазон: {start_date} - {end_date}")
    print("=" * 60)
    
    # Загружаем список логов
    logs = []
    with open(index_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            logs.append(row)
    
    print(f"Логов для обработки: {len(logs)}")
    
    # Словарь для результатов: result[дата][датчик] = (время, напряжение)
    result = {}
    total_found = 0
    
    # Обрабатываем каждый лог
    for i, log_info in enumerate(logs, 1):
        sensor_id = log_info['sensor_id']
        log_path = log_info['log_path']
        
        print(f"\rОбработка {i}/{len(logs)}: {sensor_id}", end='', flush=True)
        
        found = extract_battery_from_file(log_path, sensor_id, start_date, end_date, result)
        total_found += found
    
    print("\n" + "=" * 60)
    
    if total_found == 0:
        print("Данные не найдены!")
        return
    
    # Получаем все даты и все датчики
    all_dates = sorted(result.keys())
    all_sensors = set()
    for date_data in result.values():
        all_sensors.update(date_data.keys())
    all_sensors = sorted(all_sensors)
    
    print(f"Найдено записей: {total_found}")
    print(f"Всего дней: {len(all_dates)}")
    print(f"Всего датчиков: {len(all_sensors)}")
    
    # Сохраняем результат
    output_file = f'battery_table_{start_date}_{end_date}.csv'
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['date'] + all_sensors)
        
        for date in all_dates:
            row = [date]
            date_data = result[date]
            for sensor in all_sensors:
                if sensor in date_data:
                    _, voltage = date_data[sensor]
                    row.append(f"{voltage:.4f}")
                else:
                    row.append('')
            writer.writerow(row)
    
    print(f"Результат сохранен в {output_file}")
    
    # Покажем статистику по дням
    print("\nСтатистика по дням (первые 10):")
    for date in all_dates[:10]:
        count = len(result[date])
        print(f"  {date}: {count} датчиков")

if __name__ == '__main__':
    main()
