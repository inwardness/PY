; Inno Setup Script
; Скачать Inno Setup: https://jrsoftware.org/isdl.php

[Setup]
AppName=GPS Log Parser
AppVersion=1.0
DefaultDirName={pf}\GPSLogParser
DefaultGroupName=GPS Log Parser
UninstallDisplayIcon={app}\scan_logs.exe
Compression=lzma2
SolidCompression=yes
OutputDir=installer
OutputBaseFilename=GPS_Log_Parser_Setup
PrivilegesRequired=admin

[Languages]
Name: "russian"; MessagesFile: "compiler:Languages\Russian.isl"

[Files]
; Основные exe файлы
Source: "dist\scan_logs.exe"; DestDir: "{app}"
Source: "dist\extract_gps.exe"; DestDir: "{app}"
Source: "dist\settings.ini"; DestDir: "{app}"; Flags: onlyifdoesntexist
Source: "dist\settings_example.ini"; DestDir: "{app}"
Source: "dist\run_me.bat"; DestDir: "{app}"

; Документация
Source: "README.md"; DestDir: "{app}"; Flags: isreadme

[Icons]
Name: "{group}\Сканирование логов"; Filename: "{app}\scan_logs.exe"
Name: "{group}\Извлечение GPS"; Filename: "{app}\extract_gps.exe"
Name: "{group}\Настройки"; Filename: "{app}\settings.ini"
Name: "{group}\Командная строка"; Filename: "{app}\run_me.bat"
Name: "{group}\Удаление"; Filename: "{uninstallexe}"

[Run]
; Открываем папку после установки
Filename: "{app}"; Description: "Открыть папку с программой"; Flags: postinstall shellexec

[UninstallRun]
; Чистим временные файлы
Filename: "{cmd}"; Parameters: "/c del /q /s ""{app}\output\*.*"""; Flags: runhidden