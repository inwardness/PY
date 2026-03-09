#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import csv
import re
import sys
import os
from datetime import datetime
from collections import defaultdict
from pathlib import Path

# Добавляем импорт конфига
try:
    from config_loader import load_config, ensure_output_dir
except ImportError:
    # Если файл рядом
    sys.path.append(os.path.dirname(__file__))
    from config_loader import load_config, ensure_output_dir

def extract_all_gps_from_file(log_path, sensor_id, start_date, end_date, all_data, error_sensors):
    """Читает ВСЕ GPS-позиции, помечает датчики с ошибками"""
    
    start = datetime.strptime(start_date, '%Y-%m-%d').date()
    end = datetime.strptime(end_date, '%Y-%m-%d').date()
    
    had_errors = False
    
    try:
        with open(log_path, 'r', encoding='utf-8', errors='ignore') as f:
            lines = f.readlines()
        
        i = 0
        file_found = 0
        block_num = 0
        
        while i < len(lines):
            if re.match(r'^\[GPS\d{5}\]$', lines[i].strip()):
                block_num += 1
                # Собираем блок
                block = []
                j = i
                while j < len(lines) and (j == i or not lines[j].strip().startswith('[')):
                    block.append(lines[j].strip())
                    j += 1
                
                # Ищем данные
                date_str = None
                time_str = None
                lon = lat = alt = None
                
                for line in block:
                    if 'UTC Time =' in line:
                        match = re.search(r'"(\d{4}/\d{2}/\d{2}),(\d{2}:\d{2}:\d{2})"', line)
                        if match:
                            date_str = match.group(1).replace('/', '-')
                            time_str = match.group(2)
                    
                    elif line.lstrip().startswith('Longitude'):
                        val = line.split('=')[1].strip()
                        try:
                            lon = float(val)
                        except ValueError:
                            had_errors = True
                            lon = 0
                    
                    elif line.lstrip().startswith('Latitude'):
                        val = line.split('=')[1].strip()
                        try:
                            lat = float(val)
                        except ValueError:
                            had_errors = True
                            lat = 0
                    
                    elif line.lstrip().startswith('Altitude'):
                        val = line.split('=')[1].strip()
                        try:
                            alt = float(val)
                        except ValueError:
                            had_errors = True
                            alt = 0
                
                # Если координаты спарсились
                if date_str and lat is not None and lon is not None:
                    log_date = datetime.strptime(date_str, '%Y-%m-%d').date()
                    if start <= log_date <= end:
                        dt_str = f"{date_str} {time_str}"
                        
                        if sensor_id not in all_data:
                            all_data[sensor_id] = []
                        
                        all_data[sensor_id].append({
                            'datetime': dt_str,
                            'latitude': lat,
                            'longitude': lon,
                            'altitude': alt if alt is not None else 0
                        })
                        file_found += 1
                
                i = j
            else:
                i += 1
        
        # Если были ошибки - добавляем в список
        if had_errors:
            error_sensors.add(sensor_id)
            print(f"\n  {sensor_id}: обнаружены ошибки парсинга")
        
        return file_found
        
    except Exception as e:
        print(f"\n  Ошибка в {sensor_id}: {e}")
        error_sensors.add(sensor_id)
        return 0

def main():
    # Загружаем конфигурацию
    config = load_config('settings.ini')
    output_dir = ensure_output_dir(config['output_dir'])
    
    if len(sys.argv) < 4:
        print("Использование: python extract_gps.py <индексный_файл> <начало> <конец>")
        print("Пример: python extract_gps.py log_index_2025-09-01_2026-01-01.csv 2025-09-01 2026-01-01")
        print(f"\n📁 Индексные файлы ищутся в: {output_dir}")
        return
    
    index_file = sys.argv[1]
    start_date = sys.argv[2]
    end_date = sys.argv[3]
    
    # Проверяем, есть ли файл в output/
    index_path = Path(output_dir) / index_file
    if not index_path.exists():
        # Если не нашли в output/, ищем в текущей директории
        index_path = Path(index_file)
        if not index_path.exists():
            print(f"❌ Файл {index_file} не найден!")
            print(f"   Искали в: {output_dir}")
            print(f"   И в текущей директории: {os.getcwd()}")
            return
    
    print(f"📁 Загружаем индекс из {index_path}")
    print(f"📅 Диапазон: {start_date} - {end_date}")
    print("=" * 60)
    
    # Загружаем список логов
    logs = []
    with open(index_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            logs.append(row)
    
    print(f"📊 Логов для обработки: {len(logs)}")
    print("=" * 60)
    
    # Словарь: ключ = sensor_id, значение = список записей
    all_data = defaultdict(list)
    # Множество датчиков с ошибками
    error_sensors = set()
    
    print("🔍 Сканируем файлы...\n")
    
    for i, log_info in enumerate(logs, 1):
        sensor_id = log_info['sensor_id']
        log_path = log_info['log_path']
        
        print(f"\r{i}/{len(logs)}: {sensor_id}", end='', flush=True)
        
        extract_all_gps_from_file(log_path, sensor_id, start_date, end_date, all_data, error_sensors)
    
    print("\n" + "=" * 60)
    
    if not all_data:
        print("❌ Данные не найдены!")
        return
    
    # Подсчет статистики
    total_records = sum(len(records) for records in all_data.values())
    
    print(f"\n📊 Всего записей: {total_records}")
    print(f"📊 Всего датчиков с данными: {len(all_data)}")
    print(f"⚠️  Датчиков с ошибками парсинга: {len(error_sensors)}")
    
    # СОЗДАЕМ ДИРЕКТОРИЮ ДЛЯ РЕЗУЛЬТАТОВ
    result_dir = output_dir / f'gps_data_{start_date}_{end_date}'
    result_dir.mkdir(parents=True, exist_ok=True)
    
    # СОХРАНЯЕМ ФАЙЛЫ ДАТЧИКОВ
    print("\n💾 Сохраняем файлы датчиков...")
    
    for sensor_id, records in all_data.items():
        records.sort(key=lambda x: x['datetime'])
        
        # Формируем имя файла с пометкой если были ошибки
        if sensor_id in error_sensors:
            filename = result_dir / f"{sensor_id}!.csv"
            status = "ERRORS"
        else:
            filename = result_dir / f"{sensor_id}.csv"
            status = "GOOD"
        
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['datetime', 'latitude', 'longitude', 'altitude'])
            
            for rec in records:
                writer.writerow([
                    rec['datetime'],
                    f"{rec['latitude']:.6f}",
                    f"{rec['longitude']:.6f}",
                    f"{rec['altitude']:.1f}"
                ])
        
        print(f"  {filename.name}: {len(records)} записей [{status}]")
    
    # ДЕЙЛИ САММАРИ (первая запись за день)
    print("\n📊 Создаем daily summary...")
    
    # Собираем первые записи за день
    daily_first = defaultdict(dict)
    for sensor_id, records in all_data.items():
        seen_dates = set()
        for rec in records:
            date = rec['datetime'][:10]
            if date not in seen_dates:
                seen_dates.add(date)
                daily_first[date][sensor_id] = rec
    
    all_dates = sorted(daily_first.keys())
    all_sensors = sorted(all_data.keys())
    
    # Таблица с координатами
    table_file = result_dir / "daily_summary.csv"
    with open(table_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['date'] + all_sensors)
        
        for date in all_dates:
            row = [date]
            for sensor in all_sensors:
                if sensor in daily_first[date]:
                    rec = daily_first[date][sensor]
                    cell = f"{rec['latitude']:.6f}, {rec['longitude']:.6f}, {rec['altitude']:.1f}m"
                else:
                    cell = 'no data'
                row.append(cell)
            writer.writerow(row)
    
    # README
    info_file = result_dir / "README.txt"
    with open(info_file, 'w', encoding='utf-8') as f:
        f.write(f"GPS данные за период {start_date} - {end_date}\n")
        f.write("=" * 60 + "\n")
        f.write(f"Всего датчиков: {len(all_data)}\n")
        f.write(f"Всего записей: {total_records}\n")
        f.write(f"Датчиков с ошибками парсинга (!): {len(error_sensors)}\n")
        
        if error_sensors:
            f.write("\nДатчики с ошибками (в имени файла '!'):\n")
            for sensor_id in sorted(error_sensors):
                f.write(f"  {sensor_id}!\n")
    
    print(f"\n✅ Результаты сохранены в папке: {result_dir}")
    print(f"  - {len(all_data)} файлов датчиков")
    print(f"  - {len(error_sensors)} из них с пометкой '!'")
    print(f"  - daily_summary.csv")
    print(f"  - README.txt")

if __name__ == '__main__':
    main()