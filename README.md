<div align="center">

# ⚡ ASC.nexus — NEXUS TERMINAL
### Multi-Module Asynchronous CLI Suite for Windows Administration, Security & AI

![Version](https://img.shields.io/badge/version-4.0.0--ULTRA--MONOLITH-brightgreen?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.11%2B-blue?style=for-the-badge&logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/OS-Windows%2010%2F11-0078D6?style=for-the-badge&logo=windows&logoColor=white)
![AI](https://img.shields.io/badge/AI-Google%20Gemini-8E75B2?style=for-the-badge&logo=googlegemini&logoColor=white)
![Crypto](https://img.shields.io/badge/Crypto-AES--256--GCM-red?style=for-the-badge)

**Developed by Arts Code Studio Team**

[🇺🇸 English Version](#-english-version) • [🇷🇺 Русская версия](#-русская-версия)

</div>

---

## 🇺🇸 English Version

### 📌 Overview

**ASC.nexus (`NEXUS TERMINAL`)** is a monolithic, asynchronous Python CLI toolkit designed for **Windows 10/11**. It combines system diagnostics, network reconnaissance, AES-256-GCM cryptography, NTFS forensic analysis, process monitoring, and **Google Gemini AI** integration into a single stylized hacker-style terminal interface.

### ✨ Key Features

- 🌐 **Network & Reconnaissance**: Public IP geolocation, async port scanner, SOCKS5 proxy scraper, DNS & RDAP WHOIS lookup, HTTP header inspector, speedtest, TCP listener/client, and Windows Wi-Fi password auditor.
- 💻 **Windows System Control**: Process manager & sentry watchdog, Windows services & Task Scheduler inspector, Registry editor, temp cleaner, volume/brightness control, and live hardware/sensor dashboard.
- 🔐 **Cryptography & Vault**: File encryption/decryption using **AES-256-GCM** (`scrypt` KDF) with automatic 3-pass shredding of originals, password generator, multi-hash calculator, Base64 tool, ASCII QR generator, and local JSON vault.
- 🔍 **Filesystem & Forensics**: Syntax-highlighted file viewer, HEX dump viewer, recursive content search (`grep`), and **NTFS Alternate Data Streams (ADS)** inspection.
- 🧠 **AI Cognitive Agent**: Built-in `ai` command powered by **Google Gemini** (`gemini-1.5-flash` / `gemini-pro`) running asynchronously without freezing the terminal.
- 🎨 **Visuals & Media**: Rich tables & live dashboards, Matrix digital rain effect, Windows 10/11 toast notifications, system alerts, and silent screen capture.

---

### ⚙️ Installation

#### 1. Prerequisites
- **OS**: Windows 10 / Windows 11 (some modules rely on `netsh`, `winreg`, `powershell`, `schtasks`, `wmi`)
- **Python**: 3.10 or 3.11+

#### 2. Clone the Repository
```bash
git clone https://github.com/ASCTeam-prog/ASC.nexus.git
cd ASC.nexus
```

#### 3. Install Dependencies
```bash
pip install aiohttp psutil rich prompt_toolkit qrcode art colorama scapy winotify speedtest-cli pycryptodome python-dotenv google-generativeai pyautogui
```

#### 4. Configure Environment Variables (`.env`)
Create a `.env` file in the project root directory to enable the Google Gemini AI module:
```env
GEMINI_API_KEY=your_google_gemini_api_key_here
```

---

### 🚀 Usage

Run the script (Administrator privileges are recommended for full access to system services, Wi-Fi profiles, registry, and cleanup tools):

```bash
python main.py
```

#### Quick Interactive Menu
At startup, you can press a number shortcut or enter any full command directly into the `nexus@terminal:!#` prompt:

| Shortcut | Module | Executed Command |
| :---: | :--- | :--- |
| `[1]` | **Network Scanner / WLAN** | `wifi` |
| `[2]` | **System Diagnostics** | `sysinfo` |
| `[3]` | **AI Cognitive Agent** | `ai` |
| `[4]` | **AES-256 Encryption** | `encrypt` |
| `[5]` | **Hardware Sensors** | `sensors` |
| `[6]` | **Browser Audit** | `history` |
| `[7]` | **Matrix Override** | `matrix` |
| `[0]` | **Exit System** | `exit` |

---

### 📜 Command Registry

<details>
<summary><b>Click to expand all 45+ built-in commands</b></summary>

#### 🟣 Core & AI
| Command | Usage | Description |
| :--- | :--- | :--- |
| `help` | `help` | Display the full command registry table |
| `clear` | `clear` | Clear screen and reload the banner |
| `ai` | `ai <prompt>` | Query the Google Gemini AI agent |
| `logs` | `logs` | View the last 20 events from `nexus_session.log` |
| `silent` | `silent` | Toggle stealth mode (masks sensitive vault entries) |
| `exit` | `exit` | Safely shut down Nexus Core |

#### 🌐 Network & Web
| Command | Usage | Description |
| :--- | :--- | :--- |
| `ip` | `ip` | Check public IP address and geolocation |
| `vpn` | `vpn <de\|nl\|fr\|pl\|off>` | Simulated VPN tunnel status & handshake |
| `scan` | `scan <ip> <ports>` | Fast async port scanner (e.g., `scan 127.0.0.1 1-1000`) |
| `proxy` | `proxy` | Scrape fresh SOCKS5 proxies from Geonode API |
| `dns` | `dns <domain>` | Resolve domain A-records |
| `headers` | `headers <url>` | Inspect HTTP response headers |
| `speedtest` | `speedtest` | Test internet bandwidth via `speedtest-cli` |
| `whois` | `whois <domain>` | RDAP domain intelligence lookup |
| `wifi` | `wifi` | Extract saved Windows Wi-Fi SSIDs & passwords |
| `ping` | `ping <host>` | Extended ICMP ping diagnostics |
| `listen` | `listen [port]` | Start local TCP port listener (default: `4444`) |
| `connect` | `connect <ip> <port>` | Send handshake to a remote Nexus listener |
| `weather` | `weather [city]` | Show current weather via `wttr.in` |
| `short` | `short <url>` | Shorten a URL via TinyURL API |
| `history` | `history [chrome\|edge]` | Extract recent Chrome/Edge browsing history |

#### 💻 System & Hardware
| Command | Usage | Description |
| :--- | :--- | :--- |
| `sysinfo` | `sysinfo` | Display OS, CPU, RAM, Disk, and Python specs |
| `monitor` | `monitor` | Live real-time CPU, RAM & Network dashboard |
| `sensors` | `sensors` | Battery, temperature, and fan diagnostics |
| `ps` | `ps` | List top 15 running processes by RAM usage |
| `kill` | `kill <pid\|name>` | Terminate process by PID or name |
| `sentry` | `sentry <kill\|protect> <name>` | Auto-kill or monitor a target process |
| `services` | `services [-all]` | List Windows services and statuses |
| `tasks` | `tasks` | Query Windows Task Scheduler jobs |
| `startup` | `startup` | List Windows Registry startup applications |
| `reg` | `reg <get\|set> <path> ...` | Read or write Windows Registry keys |
| `clean` | `clean` | Clean Windows `Temp` and `Prefetch` directories |
| `boost` | `boost [--hard]` | Flush DNS cache & optionally restart `explorer.exe` |
| `vol` | `vol <0-100>` | Adjust system master volume |
| `bright` | `bright <0-100>` | Set LCD screen brightness (Laptops/WMI) |

#### 🔐 Cryptography & Vault
| Command | Usage | Description |
| :--- | :--- | :--- |
| `encrypt` | `encrypt <file> <password>` | Encrypt file with AES-256-GCM & shred original |
| `decrypt` | `decrypt <file.nexus> <pass>` | Decrypt a `.nexus` file |
| `vault` | `vault <add\|get\|list\|del>` | Manage local JSON vault (`nexus_vault.json`) |
| `genpass` | `genpass [length]` | Generate high-entropy random password |
| `hash` | `hash <text \| -f file>` | Calculate MD5, SHA1, SHA256, and SHA512 hashes |
| `encode` | `encode <e\|d> <text>` | Base64 encoder / decoder |
| `qr` | `qr <text_or_url>` | Render an ASCII QR code in the terminal |

#### 📂 Filesystem, Forensics & Visuals
| Command | Usage | Description |
| :--- | :--- | :--- |
| `ls` | `ls [path]` | List directory contents with sizes and dates |
| `cat` | `cat <file>` | Read file with syntax highlighting |
| `find` | `find <mask>` | Recursively search files by name mask |
| `grep` | `grep <query>` | Search text inside local `.txt/.py/.log/.json/.ini` files |
| `hex` | `hex <file>` | Binary HEX/ASCII viewer (first 256 bytes) |
| `forensic` | `forensic <file>` | File timestamps & NTFS Alternate Data Streams (ADS) check |
| `shred` | `shred <file>` | Securely delete file (3-pass random overwrite) |
| `screenshot`| `screenshot` | Take a silent screenshot and save as PNG |
| `matrix` | `matrix` | Classic Matrix digital rain visual effect |
| `alert` | `alert [message]` | Trigger visual warning and system beep |

</details>

---

### ⚠️ Disclaimer

This software is intended strictly for **educational purposes, authorized security auditing, and personal Windows system administration**. The authors are not responsible for any misuse or damage caused by this tool.

---
---

## 🇷🇺 Русская версия

### 📌 Описание

**ASC.nexus (`NEXUS TERMINAL`)** — это монолитный асинхронный CLI-инструментарий на Python для **Windows 10/11**. Проект объединяет в одном стилизованном консольном интерфейсе модули системного администрирования, сетевой разведки, криптографии (AES-256-GCM), форензики файловой системы NTFS и интеграцию с **Google Gemini AI**.

### ✨ Основные возможности

- 🌐 **Сеть и разведка**: определение публичного IP и геолокации, асинхронный сканер портов, парсер SOCKS5-прокси, DNS и RDAP WHOIS запросы, анализ HTTP-заголовков, замер скорости сети, локальный TCP-сервер/клиент и аудит сохранённых паролей Wi-Fi.
- 💻 **Управление Windows**: диспетчер процессов и сторожевой модуль `sentry`, просмотр служб и планировщика задач, работа с реестром, очистка временных файлов, управление громкостью/яркостью и live-мониторинг ресурсов.
- 🔐 **Криптография и хранилище**: шифрование/дешифрование файлов по стандарту **AES-256-GCM** (`scrypt` KDF) с автоматическим затиранием оригинала (шредер в 3 прохода), генератор паролей, расчёт хэшей, Base64, ASCII QR-коды и локальное JSON-хранилище.
- 🔍 **Файловая система и форензика**: просмотр кода с подсветкой синтаксиса, HEX-дамп файлов, поиск текста внутри файлов (`grep`) и проверка скрытых потоков данных **NTFS Alternate Data Streams (ADS)**.
- 🧠 **ИИ-агент**: встроенная команда `ai` на базе **Google Gemini** (`gemini-1.5-flash` / `gemini-pro`), работающая асинхронно без зависания интерфейса.
- 🎨 **Визуал и медиа**: таблицы и live-панели на базе `rich`, эффект «Матрицы», системные уведомления Windows, звуковые оповещения и скрытый захват экрана.

---

### ⚙️ Установка

#### 1. Требования
- **ОС**: Windows 10 / Windows 11 (ряд модулей использует `netsh`, `winreg`, `powershell`, `schtasks`, `wmi`)
- **Python**: 3.10 или 3.11+

#### 2. Клонирование репозитория
```bash
git clone https://github.com/ASCTeam-prog/ASC.nexus.git
cd ASC.nexus
```

#### 3. Установка зависимостей
```bash
pip install aiohttp psutil rich prompt_toolkit qrcode art colorama scapy winotify speedtest-cli pycryptodome python-dotenv google-generativeai pyautogui
```

#### 4. Настройка переменных окружения (`.env`)
Создайте файл `.env` в корневой папке проекта для работы модуля Google Gemini AI:
```env
GEMINI_API_KEY=ваш_ключ_google_gemini_api
```

---

### 🚀 Запуск и использование

Запустите скрипт (для полного доступа к службам, профилям Wi-Fi, реестру и системной очистке рекомендуется запуск от имени администратора):

```bash
python main.py
```

#### Быстрое меню
После запуска можно выбрать пункт меню по цифре или ввести любую команду вручную в строке `nexus@terminal:!#`:

| Клавиша | Модуль | Запускаемая команда |
| :---: | :--- | :--- |
| `[1]` | **Сетевой сканер / Wi-Fi** | `wifi` |
| `[2]` | **Диагностика системы** | `sysinfo` |
| `[3]` | **ИИ-агент (Gemini)** | `ai` |
| `[4]` | **Шифрование AES-256** | `encrypt` |
| `[5]` | **Аппаратные сенсоры** | `sensors` |
| `[6]` | **Аудит браузера** | `history` |
| `[7]` | **Режим Матрицы** | `matrix` |
| `[0]` | **Выход** | `exit` |

---

### 📜 Список всех команд

<details>
<summary><b>Нажмите, чтобы развернуть полный список (45+ команд)</b></summary>

#### 🟣 Ядро и ИИ
| Команда | Использование | Описание |
| :--- | :--- | :--- |
| `help` | `help` | Показать таблицу всех зарегистрированных команд |
| `clear` | `clear` | Очистить экран и перерисовать баннер |
| `ai` | `ai <запрос>` | Запрос к нейросети Google Gemini |
| `logs` | `logs` | Просмотр последних 20 событий из `nexus_session.log` |
| `silent` | `silent` | Режим скрытности (маскирует значения в `vault`) |
| `exit` | `exit` | Безопасное завершение работы Nexus |

#### 🌐 Сеть и Веб
| Команда | Использование | Описание |
| :--- | :--- | :--- |
| `ip` | `ip` | Проверка публичного IP и геолокации |
| `vpn` | `vpn <de\|nl\|fr\|pl\|off>` | Симуляция переключения VPN-туннеля |
| `scan` | `scan <ip> <порты>` | Быстрый асинхронный сканер портов (напр. `scan 127.0.0.1 1-1000`) |
| `proxy` | `proxy` | Парсинг свежих SOCKS5-прокси через Geonode API |
| `dns` | `dns <домен>` | Получение A-записей домена |
| `headers` | `headers <url>` | Анализ HTTP-заголовков ответа сервера |
| `speedtest` | `speedtest` | Замер скорости интернета через `speedtest-cli` |
| `whois` | `whois <домен>` | Поиск информации о домене через RDAP |
| `wifi` | `wifi` | Извлечение сохранённых профилей и паролей Wi-Fi |
| `ping` | `ping <хост>` | Расширенная ICMP-диагностика (ping) |
| `listen` | `listen [порт]` | Запуск локального TCP-прослушивателя (по умолч. `4444`) |
| `connect` | `connect <ip> <порт>` | Отправка handshake удалённому узлу Nexus |
| `weather` | `weather [город]` | Прогноз погоды через `wttr.in` |
| `short` | `short <url>` | Сокращение ссылки через TinyURL API |
| `history` | `history [chrome\|edge]` | Извлечение истории браузера Chrome/Edge |

#### 💻 Система и Железо
| Команда | Использование | Описание |
| :--- | :--- | :--- |
| `sysinfo` | `sysinfo` | Подробная сводка по ОС, CPU, RAM, диску и Python |
| `monitor` | `monitor` | Live-панель нагрузки CPU, RAM и сети в реальном времени |
| `sensors` | `sensors` | Состояние батареи, температур и вентиляторов |
| `ps` | `ps` | Топ-15 процессов по потреблению оперативной памяти |
| `kill` | `kill <pid\|имя>` | Принудительное завершение процесса |
| `sentry` | `sentry <kill\|protect> <имя>` | Авто-завершение или мониторинг указанного процесса |
| `services` | `services [-all]` | Список служб Windows и их статусы |
| `tasks` | `tasks` | Просмотр задач Планировщика заданий Windows |
| `startup` | `startup` | Список программ автозагрузки из реестра Windows |
| `reg` | `reg <get\|set> <путь> ...` | Чтение и запись ключей реестра Windows |
| `clean` | `clean` | Очистка папок `Temp` и `Prefetch` |
| `boost` | `boost [--hard]` | Сброс DNS-кэша и (опционально) перезапуск `explorer.exe` |
| `vol` | `vol <0-100>` | Установка системной громкости |
| `bright` | `bright <0-100>` | Регулировка яркости экрана (для ноутбуков / WMI) |

#### 🔐 Криптография и Хранилище
| Команда | Использование | Описание |
| :--- | :--- | :--- |
| `encrypt` | `encrypt <файл> <пароль>` | Шифрование файла AES-256-GCM с удалением оригинала |
| `decrypt` | `decrypt <файл.nexus> <пароль>` | Расшифровка `.nexus` файла |
| `vault` | `vault <add\|get\|list\|del>` | Управление защищённым JSON-хранилищем (`nexus_vault.json`) |
| `genpass` | `genpass [длина]` | Генератор криптостойких паролей |
| `hash` | `hash <текст \| -f файл>` | Вычисление MD5, SHA1, SHA256 и SHA512 хэшей |
| `encode` | `encode <e\|d> <текст>` | Кодирование и декодирование Base64 |
| `qr` | `qr <текст_или_ссылка>` | Генерация ASCII QR-кода прямо в терминале |

#### 📂 Файлы, Форензика и Визуал
| Команда | Использование | Описание |
| :--- | :--- | :--- |
| `ls` | `ls [путь]` | Список файлов и папок с размером и датой изменения |
| `cat` | `cat <файл>` | Чтение файла с подсветкой синтаксиса |
| `find` | `find <маска>` | Рекурсивный поиск файлов по маске имени |
| `grep` | `grep <текст>` | Поиск строки внутри локальных файлов (`.txt/.py/.log/.json/.ini`) |
| `hex` | `hex <файл>` | Просмотр бинарного файла в HEX/ASCII (первые 256 байт) |
| `forensic` | `forensic <файл>` | Анализ метаданных файла и скрытых потоков NTFS (ADS) |
| `shred` | `shred <файл>` | Безвозвратное удаление файла (3 прохода перезаписи) |
| `screenshot`| `screenshot` | Создание тихого скриншота экрана в PNG |
| `matrix` | `matrix` | Классический эффект «цифрового дождя» Матрицы |
| `alert` | `alert [сообщение]` | Визуальное предупреждение и звуковой сигнал |

</details>

---

### ⚠️ Отказ от ответственности (Disclaimer)

Данное программное обеспечение предназначено исключительно для **образовательных целей, легального аудита безопасности и администрирования собственных систем Windows**. Авторы не несут ответственности за любое неправомерное использование или причинённый ущерб.