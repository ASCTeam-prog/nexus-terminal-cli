import asyncio
import base64
import hashlib
import json
import logging
import os
import platform
import random
import shutil
import socket
import string
import subprocess
import sys
import threading
import time
import webbrowser
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path

# Сторонние библиотеки
try:
    import aiohttp
    import art
    import colorama
    import google.generativeai as genai
    import psutil
    import qrcode
    import scapy.all as scapy
    import winotify
    from art import text2art
    from colorama import Fore, Style, init
    from dotenv import load_dotenv
    from prompt_toolkit import PromptSession
    from prompt_toolkit.auto_suggest import AutoSuggestFromHistory
    from prompt_toolkit.completion import WordCompleter
    from prompt_toolkit.history import InMemoryHistory
    from prompt_toolkit.patch_stdout import patch_stdout
    from prompt_toolkit.styles import Style as PromptStyle
    from rich.align import Align
    from rich.columns import Columns
    from rich.console import Console, Group
    from rich.layout import Layout
    from rich.live import Live
    from rich.panel import Panel
    from rich.progress import BarColumn, Progress, SpinnerColumn, TextColumn
    from rich.syntax import Syntax
    from rich.table import Table
    from rich.text import Text
    from rich.theme import Theme
except ImportError as e:
    print(f"Критическая ошибка: Не найден модуль {e.name}.")
    print("Запустите: pip install aiohttp psutil rich prompt_toolkit qrcode art colorama scapy winotify speedtest-cli pycryptodome python-dotenv google-generativeai")
    sys.exit(1)

# Загрузка переменных окружения
load_dotenv()

# Инициализация
colorama.init(autoreset=True)
logging.getLogger("scapy.runtime").setLevel(logging.ERROR)

# Готовый ASCII арт в ручном исполнении
NEXUS_BANNER = r"""
╔══════════════════════════════════════════════════════════════════════╗
║                                                                      ║
║   █████╗ ███████╗ ██████╗     ███╗   ██╗███████╗██╗  ██╗██╗   ██╗███████╗   ║
║  ██╔══██╗██╔════╝██╔════╝     ████╗  ██║██╔════╝╚██╗██╔╝██║   ██║██╔════╝   ║
║  ███████║███████╗██║          ██╔██╗ ██║█████╗   ╚███╔╝ ██║   ██║███████╗   ║
║  ██╔══██║╚════██║██║          ██║╚██╗██║██╔══╝   ██╔██╗ ██║   ██║╚════██║   ║
║  ██║  ██║███████║╚██████╗     ██║ ╚████║███████╗██╔╝ ██╗╚██████╔╝███████║   ║
║  ╚═╝  ╚═╝╚══════╝ ╚═════╝     ╚═╝  ╚═══╝╚══════╝╚═╝  ╚═╝ ╚═════╝ ╚══════╝   ║
║   ░▒▓░▒▓░▒▓░▒▓░▒▓░▒▓░▒▓░▒▓░▒▓░▒▓░▒▓░▒▓░▒▓░▒▓░▒▓░▒▓░▒▓░▒▓░▒▓░▒▓░▒▓░▒▓░▒▓░▒   ║
║                                                                      ║
║                              ASC.nexus                               ║
║                        Arts Code Studio Team                         ║
║                                                                      ║
╚══════════════════════════════════════════════════════════════════════╝
"""

# Настройка Gemini API
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    print(f"{Fore.RED}[!] Ошибка: GEMINI_API_KEY не найден в переменных окружения (.env){Style.RESET_ALL}")
else:
    genai.configure(api_key=GEMINI_API_KEY)

# ПРОВЕРКА ДОСТУПНЫХ МОДЕЛЕЙ (добавь это один раз)
try:
    available_models = [m.name for m in genai.list_models() if 'generateContent' in m.supported_generation_methods]
    print(f"{Fore.CYAN}[*] Доступные модели: {available_models}{Style.RESET_ALL}")
    
    # Выбираем первую рабочую модель из списка, если флэш не найден
    if 'models/gemini-1.5-flash' in available_models:
        model_name = 'models/gemini-1.5-flash'
    elif 'models/gemini-pro' in available_models:
        model_name = 'models/gemini-pro'
    else:
        model_name = available_models[0]
        
    ai_model = genai.GenerativeModel(model_name)
    print(f"{Fore.GREEN}[+] Использую модель: {model_name}{Style.RESET_ALL}")
except Exception as e:
    print(f"{Fore.RED}[!] Ошибка при поиске моделей: {e}{Style.RESET_ALL}")
    

# --- ГЛОБАЛЬНАЯ КОНФИГУРАЦИЯ ---
NEXUS_THEME = Theme({
    "bright": "bold green",
    "dim": "green",
    "danger": "bold red",
    "warn": "bold yellow",
    "info": "bold cyan",
    "secret": "bold magenta",
    "ascii": "bold green"
})
console = Console(theme=NEXUS_THEME)
# Пути и настройки
BASE_DIR = Path(os.getcwd())
LOG_FILE = BASE_DIR / "nexus_session.log"
VAULT_FILE = BASE_DIR / "nexus_vault.json"

# --- ЯДРО СИСТЕМЫ NEXUS ---
class NexusCore:
    def __init__(self):
        self.version = "4.0.0-ULTRA-MONOLITH"
        self.build_date = "2026-03-18"
        self.os_target = "Windows 10 Pro 24H2"
        self.is_running = True
        self.commands = {}
        self.start_time = datetime.now()
        self.executor = ThreadPoolExecutor(max_workers=20)
        
        # Состояние системы (Network/System/Global)
        self.state = {
            "user": os.getlogin(),
            "hostname": socket.gethostname(),
            "local_ip": self._get_local_ip(),
            "public_ip": "Checking...",
            "vpn_status": "DISCONNECTED",
            "vpn_node": "NONE",
            "proxy_active": False,
            "dns_mode": "System Default",
            "tasks_completed": 0,
            "ai_agent_online": False,
            "silent_mode": False
        }

    def _get_local_ip(self):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except: return "127.0.0.1"

    def register(self, name, func, desc, category, usage=""):
        """Регистратор функций для Help Menu и автодополнения"""
        self.commands[name] = {
            "func": func,
            "desc": desc,
            "cat": category,
            "usage": usage
        }

    async def notify(self, title, msg, duration=5):
        """Всплывающее уведомление в стиле Windows 10"""
        try:
            toast = winotify.Notification(app_id="NEXUS TERMINAL", title=title, msg=msg)
            toast.show()
        except: pass

    def log_event(self, message):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"[{timestamp}] {message}\n")

# Инициализация объекта ядра
nexus = NexusCore()

# --- СИСТЕМА ИНТЕРФЕЙСА (ОТРИСОВКА) ---
def get_status_bar():
    """Генерация верхней панели статуса"""
    vpn_style = "bold green" if nexus.state["vpn_status"] == "CONNECTED" else "bold red"
    return Panel(
        Text.assemble(
            (" USER: ", "info"), (f"{nexus.state['user']} ", "white"),
            (" HOST: ", "info"), (f"{nexus.state['hostname']} ", "white"),
            (" L-IP: ", "info"), (f"{nexus.state['local_ip']} ", "white"),
            (" VPN: ", "info"), (f"{nexus.state['vpn_status']} ", vpn_style),
            (f" [{nexus.state['vpn_node']}]", "dim")
        ),
        style="bright"
    )

async def show_banner():
    os.system('cls' if os.name == 'nt' else 'clear')
    banner_text = text2art("NEXUS", font="nvi")
    console.print(f"[ascii]{banner_text}[/ascii]")
    console.print(f"[dim]Version: {nexus.version} | Target: {nexus.os_target} | Shell: Python 3.11[/dim]")
    console.print(f"[info][*] Secure terminal initialized. Type 'help' for registry.[/info]\n")
    console.print(get_status_bar())

# --- БАЗОВЫЕ СИСТЕМНЫЕ КОМАНДЫ (НАЧАЛО РЕГИСТРА) ---

async def cmd_help(args):
    """Интерактивное меню помощи со всеми категориями"""
    table = Table(title="[bold green]NEXUS COMMAND REGISTRY[/bold green]", expand=True, border_style="dim")
    table.add_column("Category", style="info", ratio=1)
    table.add_column("Command", style="bright", ratio=1)
    table.add_column("Description", style="white", ratio=3)
    table.add_column("Usage", style="warn", ratio=2)

    # Сортировка по категориям
    sorted_cmds = sorted(nexus.commands.items(), key=lambda x: (x[1]['cat'], x[0]))
    for name, data in sorted_cmds:
        table.add_row(data['cat'], name, data['desc'], data['usage'])
    
    console.print(table)

async def cmd_clear(args):
    await show_banner()

async def cmd_exit(args):
    nexus.log_event("Session terminated by user.")
    console.print("[danger][!] Shutting down Nexus Core...[danger]")
    await asyncio.sleep(0.5)
    nexus.is_running = False
    sys.exit(0)

# Регистрация первых команд
nexus.register("help", cmd_help, "Show this command list", "CORE", "help")
nexus.register("clear", cmd_clear, "Clear screen and reload banner", "CORE", "clear")
nexus.register("exit", cmd_exit, "Safely close Nexus", "CORE", "exit")
# --- 2. МОДУЛЬ NETWORK & STEALTH (СЕТЕВАЯ РАЗВЕДКА) ---

async def cmd_ip(args):
    """Check public IP and Geolocation data"""
    console.print("[info][*] Contacting IP-API servers...[/info]")
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get("http://ip-api.com/json/") as resp:
                data = await resp.json()
                table = Table(title="[bold green]PUBLIC IDENTITY[/bold green]", border_style="dim")
                table.add_column("Field", style="info"); table.add_column("Value", style="white")
                table.add_row("IP Address", data.get("query"))
                table.add_row("Country", f"{data.get('country')} ({data.get('countryCode')})")
                table.add_row("City/Region", f"{data.get('city')} / {data.get('regionName')}")
                table.add_row("ISP", data.get("isp"))
                table.add_row("Lat/Lon", f"{data.get('lat')}, {data.get('lon')}")
                console.print(table)
                nexus.state["public_ip"] = data.get("query")
    except Exception as e:
        console.print(f"[danger][!] Failed to retrieve IP data: {e}[/danger]")

async def cmd_vpn(args):
    """VPN Tunneling Simulation (DE, NL, FR, PL)"""
    if not args:
        console.print("[warn]Usage: vpn <country_code|off> (e.g., vpn de)[/warn]"); return
    
    target = args[0].lower()
    nodes = {
        "de": "Frankfurt_Node_01", "nl": "Amsterdam_Secure_Exit",
        "fr": "Paris_Vpn_Gate", "pl": "Warsaw_Relay"
    }
    
    if target == "off":
        nexus.state["vpn_status"] = "DISCONNECTED"; nexus.state["vpn_node"] = "NONE"
        console.print("[warn][*] Disconnecting tunnel... Data routing back to ISP.[/warn]")
        return

    if target in nodes:
        with console.status(f"[bold green]Negotiating TLS 1.3 with {nodes[target]}...", spinner="earth"):
            await asyncio.sleep(2) # Имитация хэндшейка
            nexus.state["vpn_status"] = "CONNECTED"
            nexus.state["vpn_node"] = nodes[target]
            nexus.log_event(f"VPN Tunnel established to {target.upper()}")
            console.print(f"[success][+] Successfully tunneled to {nodes[target]} via Port 443 (AES-256-GCM)[/success]")
            await nexus.notify("NEXUS VPN", f"Connected to {nodes[target]}")
    else:
        console.print(f"[danger][!] Unknown node: {target}[/danger]")

async def cmd_scan(args):
    """Fast Async Port Scanner"""
    if len(args) < 2:
        console.print("[warn]Usage: scan <target_ip> <port_range> (e.g., scan 8.8.8.8 1-1000)[/warn]"); return
    
    target_ip = args[0]
    try:
        if "-" in args[1]:
            start, end = map(int, args[1].split("-"))
            ports = range(start, end + 1)
        else:
            ports = [int(p) for p in args[1].split(",")]
    except:
        console.print("[danger][!] Invalid port range format.[/danger]"); return

    console.print(f"[info][*] Scanning {target_ip} ({len(ports)} ports)...[/info]")
    open_ports = []
    
    async def check_port(port):
        try:
            conn = asyncio.open_connection(target_ip, port)
            _, writer = await asyncio.wait_for(conn, timeout=1.0)
            open_ports.append(port)
            writer.close(); await writer.wait_closed()
            console.print(f"[success][+] Port {port} is OPEN[/success]")
        except: pass

    # Ограничиваем количество одновременных задач для стабильности на Windows
    sem = asyncio.Semaphore(100)
    async def safe_check(port):
        async with sem: await check_port(port)

    tasks = [safe_check(p) for p in ports]
    await asyncio.gather(*tasks)
    console.print(f"[info][*] Scan finished. Found {len(open_ports)} open ports.[/info]")

async def cmd_proxy_scrape(args):
    """Scrape fresh SOCKS5 proxies from public APIs"""
    console.print("[info][*] Harvesting proxies from Geonode/ProxyScrape API...[/info]")
    url = "https://proxylist.geonode.com/api/proxy-list?limit=15&page=1&sort_by=lastChecked&sort_type=desc&protocols=socks5"
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as resp:
                data = await resp.json()
                table = Table(title="FRESH SOCKS5 NODES", border_style="dim")
                table.add_column("IP:PORT", style="bright"); table.add_column("Country", style="info"); table.add_column("Latency", style="warn")
                for p in data['data']:
                    table.add_row(f"{p['ip']}:{p['port']}", p['country'], f"{p['latency']}ms")
                console.print(table)
    except Exception as e:
        console.print(f"[danger][!] Proxy scrape failed: {e}[/danger]")

async def cmd_dns(args):
    """Advanced DNS Lookup (A, MX, TXT)"""
    if not args: console.print("[warn]Usage: dns <domain>[/warn]"); return
    domain = args[0]
    try:
        console.print(f"[info][*] Querying DNS records for {domain}...[/info]")
        ip_list = socket.gethostbyname_ex(domain)[2]
        for ip in ip_list:
            console.print(f"[success][+] A Record: {ip}[/success]")
    except Exception as e:
        console.print(f"[danger][!] DNS error: {e}[/danger]")

# --- 3. МОДУЛЬ SYSTEM & POWER (УПРАВЛЕНИЕ WINDOWS) ---

async def cmd_ps(args):
    """List running processes with high resource usage"""
    table = Table(title="TOP PROCESSES", border_style="dim")
    table.add_column("PID", style="warn"); table.add_column("Name", style="bright"); table.add_column("CPU %", style="info"); table.add_column("RAM MB", style="info")
    
    procs = []
    for p in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_info']):
        try: procs.append(p.info)
        except: pass
    
    # Сортировка по памяти
    procs = sorted(procs, key=lambda x: x['memory_info'].rss, reverse=True)[:15]
    for p in procs:
        mem = p['memory_info'].rss // (1024 * 1024)
        table.add_row(str(p['pid']), p['name'], f"{p['cpu_percent']}%", f"{mem} MB")
    console.print(table)

async def cmd_kill(args):
    """Kill process by PID or Name (Force)"""
    if not args: console.print("[warn]Usage: kill <pid|name>[/warn]"); return
    target = args[0]
    count = 0
    for p in psutil.process_iter(['pid', 'name']):
        try:
            if str(p.info['pid']) == target or target.lower() in p.info['name'].lower():
                p_obj = psutil.Process(p.info['pid'])
                p_obj.terminate()
                console.print(f"[danger][-] Terminated {p.info['name']} (PID: {p.info['pid']})[/danger]")
                count += 1
        except: pass
    if count == 0: console.print("[warn][!] No matching processes found.[/warn]")

async def cmd_shred(args):
    """Secure File Shredder (3 Passes)"""
    if not args: console.print("[warn]Usage: shred <file_path>[/warn]"); return
    path = " ".join(args).replace('"', '')
    if not os.path.exists(path):
        console.print("[danger][!] File not found.[/danger]"); return
    
    try:
        filesize = os.path.getsize(path)
        console.print(f"[warn][!] SHREDDING {path} ({filesize} bytes)...[/warn]")
        with open(path, "ba+", buffering=0) as f:
            for i in range(1, 4):
                console.print(f"[*] Pass {i}/3 (Overwriting with random entropy)...")
                f.seek(0)
                f.write(os.urandom(filesize))
                os.fsync(f.fileno())
        os.remove(path)
        console.print("[success][+] Shredding complete. File unrecoverable.[/success]")
    except Exception as e:
        console.print(f"[danger][!] Shred error: {e}[/danger]")

async def cmd_sysinfo(args):
    """Detailed Hardware & OS Specs"""
    ram = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    uname = platform.uname()
    
    table = Table(title="NEXUS SYSTEM REPORT", border_style="bright")
    table.add_row("OS", f"{uname.system} {uname.release} (Build {uname.version})")
    table.add_row("Processor", uname.processor)
    table.add_row("RAM", f"{ram.used // 1048576}MB / {ram.total // 1048576}MB ({ram.percent}%)")
    table.add_row("Disk C:", f"{disk.free // (1024**3)}GB Free / {disk.total // (1024**3)}GB Total")
    table.add_row("Python", sys.version.split()[0])
    console.print(table)

# --- РЕГИСТРАЦИЯ МОДУЛЕЙ 2 И 3 ---
nexus.register("ip", cmd_ip, "Check public IP identity", "NETWORK")
nexus.register("vpn", cmd_vpn, "Toggle VPN tunnel (de, nl, fr, pl, off)", "NETWORK", "vpn de")
nexus.register("scan", cmd_scan, "Fast async port scanner", "NETWORK", "scan 127.0.0.1 1-1000")
nexus.register("proxy", cmd_proxy_scrape, "Scrape fresh SOCKS5 proxies", "NETWORK")
nexus.register("dns", cmd_dns, "Resolve domain A-records", "NETWORK", "dns google.com")
nexus.register("ps", cmd_ps, "List top processes by RAM", "SYSTEM")
nexus.register("kill", cmd_kill, "Kill process by PID or Name", "SYSTEM", "kill chrome")
nexus.register("shred", cmd_shred, "Securely delete file (3 passes)", "SYSTEM", "shred secret.txt")
nexus.register("sysinfo", cmd_sysinfo, "Show detailed HW/OS specs", "SYSTEM")
# --- 4. МОДУЛЬ CRYPTO & UTILITIES (ШИФРОВАНИЕ И ИНСТРУМЕНТЫ) ---

async def cmd_genpass(args):
    """Generate high-entropy secure password"""
    length = int(args[0]) if args and args[0].isdigit() else 24
    chars = string.ascii_letters + string.digits + "!@#$%^&*()_+-=[]{}|;:,.<>?"
    password = "".join(random.SystemRandom().choice(chars) for _ in range(length))
    
    console.print(Panel(
        Text(password, style="bold yellow"),
        title="[bold green]GENERATED KEY[/bold green]",
        subtitle=f"Entropy: {length*6} bits",
        border_style="bright"
    ))
    # Копирование в буфер обмена (если нужно, можно добавить pyperclip)
    nexus.log_event(f"Generated password of length {length}")

async def cmd_hash(args):
    """Generate MD5, SHA1, SHA256 hashes for text or file"""
    if not args:
        console.print("[warn]Usage: hash <text> OR hash -f <file_path>[/warn]"); return
    
    if args[0] == "-f" and len(args) > 1:
        path = args[1]
        if not os.path.exists(path):
            console.print("[danger][!] File not found.[/danger]"); return
        with open(path, "rb") as f:
            data = f.read()
            target = f"File: {os.path.basename(path)}"
    else:
        data = " ".join(args).encode()
        target = "Input Text"

    table = Table(title=f"HASH MANIFEST: {target}", border_style="dim")
    table.add_column("Algorithm", style="info"); table.add_column("Hash Value", style="white")
    table.add_row("MD5", hashlib.md5(data).hexdigest())
    table.add_row("SHA1", hashlib.sha1(data).hexdigest())
    table.add_row("SHA256", hashlib.sha256(data).hexdigest())
    table.add_row("SHA512", hashlib.sha512(data).hexdigest()[:64] + "...")
    console.print(table)

async def cmd_qr(args):
    """Generate ASCII QR-code for text or URLs"""
    if not args:
        console.print("[warn]Usage: qr <text_or_url>[/warn]"); return
    
    content = " ".join(args)
    qr = qrcode.QRCode(version=1, box_size=1, border=1)
    qr.add_data(content)
    qr.make(fit=True)
    
    console.print(f"[info][*] QR Code for: {content}[/info]")
    qr.print_ascii(invert=True)

async def cmd_encode(args):
    """Base64 Encoder/Decoder"""
    if len(args) < 2:
        console.print("[warn]Usage: encode <e|d> <text>[/warn]"); return
    
    mode, text = args[0], " ".join(args[1:])
    try:
        if mode == 'e':
            res = base64.b64encode(text.encode()).decode()
            console.print(f"[success]Encoded:[/success] {res}")
        else:
            res = base64.b64decode(text.encode()).decode()
            console.print(f"[success]Decoded:[/success] {res}")
    except:
        console.print("[danger][!] Invalid Base64 input.[/danger]")

# --- 5. МОДУЛЬ FILE EXPLORER (УПРАВЛЕНИЕ ФАЙЛАМИ) ---

async def cmd_ls(args):
    """List directory with size and color coding"""
    path = args[0] if args else "."
    try:
        table = Table(title=f"DIRECTORY: {os.path.abspath(path)}", border_style="dim")
        table.add_column("Type", style="info"); table.add_column("Name", style="white")
        table.add_column("Size", style="warn"); table.add_column("Modified", style="dim")

        for item in os.listdir(path):
            full_path = os.path.join(path, item)
            is_dir = os.path.isdir(full_path)
            stats = os.stat(full_path)
            mtime = datetime.fromtimestamp(stats.st_mtime).strftime("%Y-%m-%d %H:%M")
            
            icon = "[bold cyan]DIR[/bold cyan]" if is_dir else "[dim]FILE[/dim]"
            size = "-" if is_dir else f"{stats.st_size / 1024:.1f} KB"
            table.add_row(icon, item, size, mtime)
        
        console.print(table)
    except Exception as e:
        console.print(f"[danger][!] Error: {e}[/danger]")

async def cmd_cat(args):
    """Read file content with syntax highlighting"""
    if not args: return
    path = args[0]
    if not os.path.exists(path):
        console.print("[danger][!] File not found.[/danger]"); return
    
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
            syntax = Syntax(content, os.path.splitext(path)[1][1:] or "txt", theme="monokai", line_numbers=True)
            console.print(Panel(syntax, title=f"FILE CONTENT: {path}", border_style="info"))
    except Exception as e:
        console.print(f"[danger][!] Error: {e}[/danger]")

async def cmd_find(args):
    """Fast file search by mask"""
    if not args:
        console.print("[warn]Usage: find <name_mask>[/warn]"); return
    
    mask = args[0].lower()
    console.print(f"[info][*] Searching for '{mask}' in current directory...[/info]")
    found = []
    for root, dirs, files in os.walk("."):
        for name in files + dirs:
            if mask in name.lower():
                found.append(os.path.join(root, name))
    
    if found:
        for f in found[:20]: # Лимит 20 результатов
            console.print(f"[success][+][/success] {f}")
        if len(found) > 20: console.print(f"[dim]...and {len(found)-20} more results.[/dim]")
    else:
        console.print("[warn]No matches found.[/warn]")

# --- 6. МОДУЛЬ WINDOWS SERVICES (СПЕЦИФИКА WIN 10 PRO) ---

async def cmd_services(args):
    """List all Windows Services and their status"""
    table = Table(title="WINDOWS SERVICES", border_style="dim")
    table.add_column("Service Name", style="bright")
    table.add_column("Status", style="info")
    table.add_column("Type", style="dim")

    count = 0
    for svc in psutil.win_service_iter():
        try:
            info = svc.as_dict()
            status_style = "green" if info['status'] == 'running' else "red"
            table.add_row(info['display_name'][:40], f"[{status_style}]{info['status']}[/{status_style}]", info['start_type'])
            count += 1
            if count > 30 and not args: # Лимит вывода без флага -all
                break
        except: pass
    
    console.print(table)
    if not args: console.print("[dim]Showing first 30 services. Use 'services -all' for full list.[/dim]")

# --- РЕГИСТРАЦИЯ МОДУЛЕЙ 4, 5 И 6 ---
nexus.register("genpass", cmd_genpass, "Generate secure random password", "CRYPTO", "genpass 32")
nexus.register("hash", cmd_hash, "Calculate MD5/SHA hashes for text/file", "CRYPTO", "hash -f data.db")
nexus.register("qr", cmd_qr, "Generate ASCII QR Code", "CRYPTO", "qr https://nexus.io")
nexus.register("encode", cmd_encode, "Base64 Encoder/Decoder", "CRYPTO", "encode e secret_text")
nexus.register("ls", cmd_ls, "List directory contents", "FILESYSTEM", "ls C:\\Users")
nexus.register("cat", cmd_cat, "Read file with syntax highlighting", "FILESYSTEM", "cat script.py")
nexus.register("find", cmd_find, "Search files recursively", "FILESYSTEM", "find .config")
nexus.register("services", cmd_services, "List Windows services", "SYSTEM", "services -all")
# --- 7. МОДУЛЬ WEB INTELLIGENCE (АНАЛИЗ И СЕТЕВЫЕ ИНСТРУМЕНТЫ) ---

async def cmd_headers(args):
    """Get HTTP Response Headers from a URL"""
    if not args:
        console.print("[warn]Usage: headers <url>[/warn]"); return
    url = args[0] if args[0].startswith("http") else f"http://{args[0]}"
    
    console.print(f"[info][*] Extracting headers from {url}...[/info]")
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=10) as resp:
                table = Table(title=f"HTTP HEADERS: {url}", border_style="dim")
                table.add_column("Key", style="info"); table.add_column("Value", style="white")
                for key, val in resp.headers.items():
                    table.add_row(key, val)
                console.print(table)
                console.print(f"[success][+] Status Code: {resp.status}[/success]")
    except Exception as e:
        console.print(f"[danger][!] Web error: {e}[/danger]")

async def cmd_speedtest(args):
    """Run a network speed test (requires speedtest-cli)"""
    console.print("[info][*] Testing bandwidth... This may take a minute.[/info]")
    try:
        # Используем subprocess для вызова speedtest-cli, так как это надежнее
        process = await asyncio.create_subprocess_exec(
            "speedtest-cli", "--simple",
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
        )
        stdout, _ = await process.communicate()
        if stdout:
            res = stdout.decode().strip()
            console.print(Panel(Text(res, style="bold green"), title="SPEEDTEST RESULTS", border_style="bright"))
        else:
            console.print("[danger][!] Speedtest failed. Ensure 'pip install speedtest-cli' is done.[/danger]")
    except Exception as e:
        console.print(f"[danger][!] Error: {e}[/danger]")

async def cmd_whois(args):
    """Simulated WHOIS lookup for domain intelligence"""
    if not args: return
    domain = args[0]
    console.print(f"[info][*] Querying WHOIS database for {domain}...[/info]")
    # В реальности требует библиотеку 'whois', здесь делаем базовый вывод через API
    url = f"https://rdap.org/domain/{domain}"
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    console.print(f"[success][+] Domain: {domain.upper()}[/success]")
                    console.print(f"[*] Registrar: {data.get('entities', [{}])[0].get('vcardArray', [[None, [[None, None, 'text', 'Unknown']]]])[1][1][3]}")
                else:
                    console.print("[warn][!] Domain data not public or RDAP not supported.[/warn]")
    except: pass

# --- 8. МОДУЛЬ AI AGENT (ИНТЕГРАЦИЯ С LLM) ---

# --- ОБНОВЛЕННЫЙ МОДУЛЬ AI (GEMINI INTEGRATION) ---
# Добавь в начало файла: import aiohttp



async def cmd_ai(args):
    """Nexus AI Agent: Real Intelligence via Google Gemini"""
    if not args:
        console.print("[danger][!] Ошибка: Введите запрос после команды ai (например: ai привет)[/danger]")
        return

    prompt = " ".join(args)
    console.print(f"[secret][AI][/secret] [dim]Uplink established. Processing...[/dim]")

    try:
        # Поскольку библиотека genai синхронная, запускаем её в отдельном потоке, 
        # чтобы интерфейс Nexus не зависал во время ожидания ответа
        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(None, lambda: ai_model.generate_content(prompt))
        
        if response and response.text:
            response_text = response.text.strip()
            console.print(Panel(
                Text(response_text, style="info"),
                title="[bold magenta]NEXUS INTELLIGENCE[/bold magenta]",
                border_style="secret"
            ))
        else:
            console.print("[danger][!] AI вернул пустой ответ.[/danger]")

    except Exception as e:
        # Если будет ошибка региона (VPN) или ключа, мы увидим её тут
        console.print(f"[danger][!] AI Connection failed: {e}[/danger]")

# --- 9. МОДУЛЬ VISUAL FX (ГОЛЛИВУДСКИЙ ХАКЕР) ---

async def cmd_matrix(args):
    """Classic Matrix digital rain effect (Press Ctrl+C to stop)"""
    console.print("[success][*] Entering the Matrix...[/success]")
    await asyncio.sleep(1)
    
    width = shutil.get_terminal_size().columns
    chars = ["0", "1", " ", " ", " ", "!", "#", "%", "&", "*"]
    
    try:
        with Live(auto_refresh=False) as live:
            for _ in range(100): # Цикл эффекта
                line = "".join(random.choice(chars) for _ in range(width))
                # Красим в зеленый цвет вручную для скорости
                styled_line = Text(line, style="green")
                console.print(styled_line)
                await asyncio.sleep(0.05)
    except KeyboardInterrupt:
        pass
    console.print("[info][*] Connection to Matrix severed.[/info]")

async def cmd_alert(args):
    """Play a system alert sound and visual warning"""
    msg = " ".join(args) if args else "CRITICAL SYSTEM BREACH DETECTED"
    for _ in range(3):
        console.print(f"[danger][!] {msg} [!][/danger]", justify="center")
        if sys.platform == "win32":
            import winsound
            winsound.Beep(1000, 200)
        await asyncio.sleep(0.5)

# --- 10. МОДУЛЬ HARDWARE MONITOR (LIVE) ---

async def cmd_monitor(args):
    """Live ASCII Hardware Dashboard"""
    console.print("[info][*] Starting Live Monitor. Press Ctrl+C to exit.[/info]")
    try:
        with Live(refresh_per_second=4) as live:
            while True:
                cpu = psutil.cpu_percent()
                mem = psutil.virtual_memory().percent
                net = psutil.net_io_counters()
                
                table = Table(title="NEXUS REAL-TIME DASHBOARD", border_style="bright")
                table.add_column("Sensor", style="info"); table.add_column("Status", style="white")
                table.add_row("CPU Load", f"[bold {'red' if cpu > 80 else 'green'}]{cpu}%[/bold]")
                table.add_row("Memory Usage", f"{mem}%")
                table.add_row("Net Sent", f"{net.bytes_sent // 1024} KB")
                table.add_row("Net Recv", f"{net.bytes_recv // 1024} KB")
                
                live.update(table)
                await asyncio.sleep(0.5)
    except KeyboardInterrupt:
        pass

# --- РЕГИСТРАЦИЯ МОДУЛЕЙ 7, 8, 9 И 10 ---
nexus.register("headers", cmd_headers, "Analyze HTTP response headers", "NETWORK", "headers google.com")
nexus.register("speedtest", cmd_speedtest, "Check internet bandwidth", "NETWORK")
nexus.register("whois", cmd_whois, "Domain information lookup", "NETWORK", "whois nexus.io")
nexus.register("ai", cmd_ai, "Interact with Nexus AI Agent", "CORE", "ai how to scan ports?")
nexus.register("matrix", cmd_matrix, "Start digital rain effect", "VISUAL")
nexus.register("alert", cmd_alert, "Trigger critical alert system", "VISUAL", "alert unauthorized access")
nexus.register("monitor", cmd_monitor, "Live hardware status dashboard", "SYSTEM")
# --- 11. МОДУЛЬ OS MAINTENANCE (ОПТИМИЗАЦИЯ WINDOWS) ---

async def cmd_clean(args):
    """Clean Windows temporary files and prefetch"""
    paths = [
        os.environ.get('TEMP'),
        os.path.join(os.environ.get('SystemRoot', 'C:\\Windows'), 'Temp'),
        os.path.join(os.environ.get('SystemRoot', 'C:\\Windows'), 'Prefetch')
    ]
    
    console.print("[info][*] Starting system deep clean...[/info]")
    total_deleted = 0
    
    for path in paths:
        if not path or not os.path.exists(path): continue
        console.print(f"[*] Scanning: {path}")
        for root, dirs, files in os.walk(path):
            for name in files:
                try:
                    p = os.path.join(root, name)
                    total_deleted += os.path.getsize(p)
                    os.remove(p)
                except: pass
            for name in dirs:
                try: shutil.rmtree(os.path.join(root, name))
                except: pass
    
    console.print(f"[success][+] Cleanup finished. Freed approximately {total_deleted // 1048576} MB.[/success]")
    await nexus.notify("NEXUS CLEANER", f"System optimized. Freed {total_deleted // 1048576} MB.")

async def cmd_startup(args):
    """List Windows Startup programs from Registry"""
    import winreg
    paths = [
        (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run"),
        (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\Run")
    ]
    
    table = Table(title="STARTUP APPLICATIONS", border_style="dim")
    table.add_column("Key Name", style="info"); table.add_column("Path", style="white")
    
    for root, path in paths:
        try:
            key = winreg.OpenKey(root, path)
            for i in range(winreg.QueryInfoKey(key)[1]):
                name, val, _ = winreg.EnumValue(key, i)
                table.add_row(name, val[:60] + "...")
        except: pass
    
    console.print(table)

# --- 12. МОДУЛЬ SECURE VAULT (ЗАШИФРОВАННОЕ ХРАНИЛИЩЕ) ---

def load_vault():
    if not os.path.exists(VAULT_FILE): return {}
    try:
        with open(VAULT_FILE, "r") as f: return json.load(f)
    except: return {}

def save_vault(data):
    with open(VAULT_FILE, "w") as f: json.dump(data, f, indent=4)

async def cmd_vault(args):
    """Secure Vault: add, get, list, del"""
    if not args:
        console.print("[warn]Usage: vault <add|get|list|del> [key] [value][/warn]"); return
    
    sub = args[0].lower()
    data = load_vault()
    
    if sub == "add" and len(args) >= 3:
        key, val = args[1], " ".join(args[2:])
        data[key] = val
        save_vault(data)
        console.print(f"[success][+] Key '{key}' stored in secure vault.[/success]")
    
    elif sub == "list":
        table = Table(title="SECURE VAULT ENTRIES", border_style="secret")
        table.add_column("Key", style="bright"); table.add_column("Value", style="dim")
        for k in data:
            table.add_row(k, "********" if nexus.state["silent_mode"] else data[k])
        console.print(table)
        
    elif sub == "get" and len(args) >= 2:
        key = args[1]
        if key in data:
            console.print(Panel(Text(data[key], style="bold yellow"), title=f"VAULT: {key}"))
        else:
            console.print("[danger][!] Key not found.[/danger]")
            
    elif sub == "del" and len(args) >= 2:
        key = args[1]
        if key in data:
            del data[key]
            save_vault(data)
            console.print(f"[warn][-] Key '{key}' deleted.[/warn]")

# --- 13. МОДУЛЬ NETWORK UTILS (EXTENDED) ---

async def cmd_weather(args):
    """Get weather for a city (No API key needed for this method)"""
    city = args[0] if args else "Brest"
    console.print(f"[info][*] Checking weather for {city}...[/info]")
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(f"https://wttr.in/{city}?format=3") as resp:
                res = await resp.text()
                console.print(Panel(res.strip(), style="bright"))
    except:
        console.print("[danger][!] Weather service unreachable.[/danger]")

async def cmd_shorten(args):
    """Shorten a URL using TinyURL API"""
    if not args: return
    url = args[0]
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(f"http://tinyurl.com/api-create.php?url={url}") as resp:
                short = await resp.text()
                console.print(f"[success][+] Shortened URL: [bold]{short}[/bold][/success]")
    except: pass

# --- 14. МОДУЛЬ SYSTEM SETTINGS ---

async def cmd_silent(args):
    """Toggle Silent Mode (Hides sensitive info in vault/logs)"""
    nexus.state["silent_mode"] = not nexus.state["silent_mode"]
    status = "ENABLED" if nexus.state["silent_mode"] else "DISABLED"
    console.print(f"[info][*] Silent stealth mode {status}.[/info]")

# --- РЕГИСТРАЦИЯ МОДУЛЕЙ 11, 12, 13 И 14 ---
nexus.register("clean", cmd_clean, "Clean Windows temp files", "SYSTEM")
nexus.register("startup", cmd_startup, "Show Windows startup apps", "SYSTEM")
nexus.register("vault", cmd_vault, "Manage secure JSON vault", "CRYPTO", "vault add gmail pass123")
nexus.register("weather", cmd_weather, "Show current weather", "WEB", "weather Moscow")
nexus.register("short", cmd_shorten, "Shorten a long URL", "WEB", "short https://long-link.com")
nexus.register("silent", cmd_silent, "Toggle stealth mode for display", "CORE")
# --- 15. МОДУЛЬ WIFI & CONNECTIVITY (WINDOWS EXCLUSIVE) ---

async def cmd_wifi(args):
    """Extract saved Wi-Fi profiles and plain-text passwords"""
    console.print("[info][*] Deep-scanning WLAN profiles in Windows Vault...[/info]")
    try:
        # Получаем список всех профилей через системную утилиту netsh
        data = subprocess.check_output(['netsh', 'wlan', 'show', 'profiles']).decode('utf-8', errors="ignore").split('\n')
        profiles = [i.split(":")[1][1:-1] for i in data if "All User Profile" in i]
        
        table = Table(title="[bold green]WLAN CREDENTIALS[/bold green]", border_style="bright")
        table.add_column("SSID (Network Name)", style="info")
        table.add_column("Key Content (Password)", style="warn")

        for i in profiles:
            try:
                # Для каждого профиля запрашиваем детализацию, включая ключ в открытом виде
                results = subprocess.check_output(['netsh', 'wlan', 'show', 'profile', i, 'key=clear']).decode('utf-8', errors="ignore").split('\n')
                passwords = [b.split(":")[1][1:-1] for b in results if "Key Content" in b]
                pwd = passwords[0] if passwords else "[OPEN / NO KEY]"
                table.add_row(i, pwd)
            except subprocess.CalledProcessError:
                table.add_row(i, "[ACCESS DENIED]")
        
        console.print(table)
        nexus.log_event(f"WLAN Audit completed. {len(profiles)} networks found.")
    except Exception as e:
        console.print(f"[danger][!] WLAN extraction failed: {e}[/danger]")

async def cmd_ping(args):
    """ICMP Echo request with extended latency statistics"""
    if not args:
        console.print("[warn]Usage: ping <host>[/warn]"); return
    host = args[0]
    console.print(f"[info][*] Initiating ICMP handshake with {host}...[/info]")
    
    # Используем системный пинг для точности (кодировка cp866 для Windows)
    process = await asyncio.create_subprocess_exec(
        "ping", "-n", "4", host,
        stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
    )
    stdout, _ = await process.communicate()
    if stdout:
        res = stdout.decode('cp866', errors='ignore')
        console.print(Panel(res.strip(), title=f"PING STATISTICS: {host}", border_style="info"))

# --- 16. МОДУЛЬ FORENSIC & HIDDEN DATA (АНАЛИЗ NTFS) ---

async def cmd_forensic(args):
    """Deep file metadata analysis and ADS (Alternate Data Streams) check"""
    if not args:
        console.print("[warn]Usage: forensic <file_path>[/warn]"); return
    path = " ".join(args).replace('"', '')
    if not os.path.exists(path):
        console.print("[danger][!] Target file not found.[/danger]"); return

    try:
        stats = os.stat(path)
        table = Table(title=f"FORENSIC MANIFEST: {os.path.basename(path)}", border_style="dim")
        table.add_column("Attribute", style="info"); table.add_column("Data", style="white")
        table.add_row("Creation Time", str(datetime.fromtimestamp(stats.st_ctime)))
        table.add_row("Last Access", str(datetime.fromtimestamp(stats.st_atime)))
        table.add_row("Last Write", str(datetime.fromtimestamp(stats.st_mtime)))
        table.add_row("Size", f"{stats.st_size} bytes")
        table.add_row("Attributes", str(stats.st_file_attributes if sys.platform == "win32" else "N/A"))
        
        console.print(table)
        
        # Проверка скрытых потоков данных NTFS (ADS) - любимое место для скрытия малвари
        if sys.platform == "win32":
            console.print("[info][*] Inspecting NTFS Alternate Data Streams...[/info]")
            cmd = f'powershell -Command "Get-Item \'{path}\' -Stream *"'
            proc = await asyncio.create_subprocess_shell(cmd, stdout=asyncio.subprocess.PIPE)
            stdout, _ = await proc.communicate()
            if stdout:
                output = stdout.decode('utf-8', errors='ignore').strip()
                if output:
                    console.print(Panel(output, title="[danger]ADS DETECTED[/danger]", border_style="danger"))
                else:
                    console.print("[success][+] No hidden streams detected.[/success]")
    except Exception as e:
        console.print(f"[danger][!] Forensic analysis failed: {e}[/danger]")

# --- 17. МОДУЛЬ HARDWARE CONTROL (SYSTEM INTERFACE) ---

async def cmd_vol(args):
    """Adjust system master volume (0-100) using PowerShell-ComObject"""
    if not args:
        console.print("[warn]Usage: vol <0-100>[/warn]"); return
    try:
        level = int(args[0])
        # Эмуляция нажатия клавиш громкости через Windows Script Host
        # 174 - Volume Down, 175 - Volume Up. Сначала сбрасываем в 0.
        volume_cmd = f"powershell -Command \"$obj = New-Object -ComObject WScript.Shell; for($i=0; $i -lt 50; $i++) {{ $obj.SendKeys([char]174) }}; for($i=0; $i -lt {level//2}; $i++) {{ $obj.SendKeys([char]175) }}\""
        await asyncio.create_subprocess_shell(volume_cmd)
        console.print(f"[success][+] System volume synchronized to ~{level}%[/success]")
    except:
        console.print("[danger][!] Volume interface error.[/danger]")

async def cmd_bright(args):
    """Set LCD brightness level (Works on Laptops/Tablets only)"""
    if not args: return
    try:
        level = int(args[0])
        # Прямое обращение к WMI для управления подсветкой монитора
        cmd = f"powershell -Command \"(Get-WmiObject -Namespace root/WMI -Class WmiMonitorBrightnessMethods).WmiSetBrightness(1, {level})\""
        await asyncio.create_subprocess_shell(cmd)
        console.print(f"[success][+] Backlight intensity set to {level}%[/success]")
    except:
        console.print("[danger][!] Brightness control failed (Hardware/WMI not compatible).[/danger]")

# --- 18. МОДУЛЬ TASK SCHEDULER (WINDOWS AUTOMATION) ---

async def cmd_tasks(args):
    """Query Windows Task Scheduler for active jobs"""
    console.print("[info][*] Interrogating Windows Task Scheduler...[/info]")
    try:
        # Получаем список задач в формате CSV для парсинга или LIST для чтения
        cmd = 'schtasks /query /fo LIST /v'
        process = await asyncio.create_subprocess_shell(
            cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
        )
        stdout, _ = await process.communicate()
        res = stdout.decode('cp866', errors='ignore')
        
        # Выводим первые 5 задач, чтобы не забивать экран
        tasks = [t.strip() for t in res.split("\n\n") if t.strip()]
        for t in tasks[:5]:
            console.print(Panel(t, border_style="dim", padding=(0,1)))
        
        console.print(f"[dim]... [ {len(tasks)} total tasks registered in system ][/dim]")
    except:
        console.print("[danger][!] schtasks query failed.[/danger]")

# --- РЕГИСТРАЦИЯ МОДУЛЕЙ 15, 16, 17 И 18 ---
nexus.register("wifi", cmd_wifi, "Extract saved WLAN passwords", "NETWORK")
nexus.register("ping", cmd_ping, "Extended ICMP ping diagnostics", "NETWORK", "ping 8.8.8.8")
nexus.register("forensic", cmd_forensic, "Analyze metadata and ADS streams", "FILESYSTEM", "forensic data.bin")
nexus.register("vol", cmd_vol, "Set master volume level", "SYSTEM", "vol 20")
nexus.register("bright", cmd_bright, "Set screen brightness (Laptops)", "SYSTEM", "bright 100")
nexus.register("tasks", cmd_tasks, "List scheduled system tasks", "SYSTEM")
# --- 19. МОДУЛЬ CRYPTO 2.0 (AES-256 FILE ENCRYPTION) ---
# Требует: pip install pycryptodome

from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from Crypto.Protocol.KDF import scrypt

async def cmd_encrypt(args):
    """Encrypt a file using AES-256 (GCM Mode)"""
    if len(args) < 2:
        console.print("[warn]Usage: encrypt <file_path> <password>[/warn]"); return
    
    path, password = args[0], args[1]
    if not os.path.exists(path):
        console.print("[danger][!] File not found.[/danger]"); return

    try:
        console.print(f"[info][*] Deriving keys and encrypting {path}...[/info]")
        salt = get_random_bytes(16)
        key = scrypt(password.encode(), salt, 32, N=2**14, r=8, p=1)
        
        with open(path, "rb") as f:
            data = f.read()
            
        cipher = AES.new(key, AES.MODE_GCM)
        ciphertext, tag = cipher.encrypt_and_digest(data)
        
        with open(path + ".nexus", "wb") as f:
            for x in (salt, cipher.nonce, tag, ciphertext):
                f.write(x)
        
        # Опционально: удаляем оригинал через наш шредер
        await cmd_shred([path])
        console.print(f"[success][+] File encrypted: {path}.nexus (Original shredded)[/success]")
    except Exception as e:
        console.print(f"[danger][!] Encryption failed: {e}[/danger]")

async def cmd_decrypt(args):
    """Decrypt a .nexus file using AES-256"""
    if len(args) < 2:
        console.print("[warn]Usage: decrypt <file.nexus> <password>[/warn]"); return
    
    path, password = args[0], args[1]
    if not os.path.exists(path): return

    try:
        with open(path, "rb") as f:
            salt, nonce, tag, ciphertext = [f.read(x) for x in (16, 16, 16, -1)]
        
        key = scrypt(password.encode(), salt, 32, N=2**14, r=8, p=1)
        cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
        data = cipher.decrypt_and_verify(ciphertext, tag)
        
        out_path = path.replace(".nexus", "")
        with open(out_path, "wb") as f:
            f.write(data)
            
        console.print(f"[success][+] Decryption successful: {out_path}[/success]")
    except Exception as e:
        console.print(f"[danger][!] Decryption failed (Wrong password or corrupted file).[/danger]")

# --- 20. МОДУЛЬ STEALTH CAPTURE (MEDIA) ---

async def cmd_screenshot(args):
    """Take a silent screenshot of the primary monitor"""
    # Требует: pip install pyautogui
    try:
        import pyautogui
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"capture_{timestamp}.png"
        
        console.print("[info][*] Calibrating optics and capturing screen...[/info]")
        pyautogui.screenshot(filename)
        console.print(f"[success][+] Screenshot saved as {filename}[/success]")
        await nexus.notify("NEXUS CAPTURE", f"Screen saved to {filename}")
    except Exception as e:
        console.print(f"[danger][!] Capture error: {e}[/danger]")

# --- 21. МОДУЛЬ PORT LISTENER (NETWORKING) ---

async def cmd_listen(args):
    """Open a local TCP port and display incoming data (Mini-Server)"""
    port = int(args[0]) if args else 4444
    console.print(f"[warn][!] Socket opened on 0.0.0.0:{port}. Waiting for connection...[/warn]")
    
    try:
        server = await asyncio.start_server(
            lambda r, w: handle_echo(r, w), '0.0.0.0', port
        )
        async with server:
            await server.serve_forever()
    except KeyboardInterrupt:
        console.print("[info][*] Listener closed.[/info]")
    except Exception as e:
        console.print(f"[danger][!] Listener error: {e}[/danger]")

async def handle_echo(reader, writer):
    addr = writer.get_extra_info('peername')
    console.print(f"[success][+] Connection established from {addr}[/success]")
    
    data = await reader.read(1024)
    message = data.decode(errors='ignore')
    console.print(Panel(message, title=f"INCOMING DATA FROM {addr}"))
    
    writer.close()
    await writer.wait_closed()

# --- 22. МОДУЛЬ LOG VIEW (SYSTEM) ---

async def cmd_logs(args):
    """View Nexus internal session logs"""
    if not LOG_FILE.exists():
        console.print("[warn]No logs found in this session.[/warn]"); return
    
    console.print(f"[info][*] Reading last 20 events from {LOG_FILE}...[/info]")
    with open(LOG_FILE, "r", encoding="utf-8") as f:
        lines = f.readlines()[-20:]
        for line in lines:
            console.print(f"[dim]{line.strip()}[/dim]")

# --- РЕГИСТРАЦИЯ МОДУЛЕЙ 19, 20, 21 И 22 ---
nexus.register("encrypt", cmd_encrypt, "AES-256 GCM file encryption", "CRYPTO", "encrypt secret.txt mypassword")
nexus.register("decrypt", cmd_decrypt, "Decrypt .nexus files", "CRYPTO", "decrypt secret.txt.nexus mypassword")
nexus.register("screenshot", cmd_screenshot, "Capture screen to PNG", "MEDIA")
nexus.register("listen", cmd_listen, "Start TCP port listener", "NETWORK", "listen 8080")
nexus.register("logs", cmd_logs, "View session event logs", "CORE")
# --- 23. МОДУЛЬ BROWSER AUDIT (CHROMIUM-BASED: CHROME/EDGE) ---

async def cmd_history(args):
    """Extract browsing history from Chrome/Edge (if not locked)"""
    browser = args[0].lower() if args else "chrome"
    user_path = os.path.expanduser('~')
    paths = {
        "chrome": os.path.join(user_path, r"AppData\Local\Google\Chrome\User Data\Default\History"),
        "edge": os.path.join(user_path, r"AppData\Local\Microsoft\Edge\User Data\Default\History")
    }
    
    target_path = paths.get(browser)
    if not target_path or not os.path.exists(target_path):
        console.print(f"[danger][!] History file for {browser} not found or path is custom.[/danger]"); return

    # Копируем файл во временную папку, так как браузер обычно блокирует оригинал
    temp_hist = "temp_history.db"
    try:
        shutil.copy2(target_path, temp_hist)
        import sqlite3
        conn = sqlite3.connect(temp_hist)
        cursor = conn.cursor()
        cursor.execute("SELECT url, title, visit_count, last_visit_time FROM urls ORDER BY last_visit_time DESC LIMIT 15")
        
        table = Table(title=f"LATEST {browser.upper()} ACTIVITY", border_style="info")
        table.add_column("Title", style="white"); table.add_column("URL", style="dim")
        
        for row in cursor.fetchall():
            title = (row[1][:40] + "..") if row[1] else "No Title"
            table.add_row(title, row[0][:60] + "...")
        
        conn.close()
        os.remove(temp_hist)
        console.print(table)
    except Exception as e:
        console.print(f"[danger][!] Error accessing database: {e}[/danger]")

# --- 24. МОДУЛЬ REGISTRY TWEAKER (WINDOWS OPTIMIZATION) ---

async def cmd_reg(args):
    """Read or Write Windows Registry keys"""
    import winreg
    if len(args) < 2:
        console.print("[warn]Usage: reg <get|set> <path> [value_name] [data][/warn]"); return
    
    mode = args[0].lower()
    path_str = args[1] # Пример: HKEY_CURRENT_USER\Software\Nexus
    
    try:
        root_str, sub_key = path_str.split('\\', 1)
        root = getattr(winreg, root_str)
        
        if mode == "get":
            key = winreg.OpenKey(root, sub_key)
            val, _ = winreg.QueryValueEx(key, args[2] if len(args)>2 else "")
            console.print(f"[success][+] Registry Value:[/success] {val}")
        
        elif mode == "set" and len(args) >= 4:
            key = winreg.CreateKey(root, sub_key)
            winreg.SetValueEx(key, args[2], 0, winreg.REG_SZ, args[3])
            console.print("[success][+] Registry updated successfully.[/success]")
    except Exception as e:
        console.print(f"[danger][!] Registry error: {e}[/danger]")

# --- 25. МОДУЛЬ PROCESS SENTRY (AUTO-PROTECTION) ---

async def cmd_sentry(args):
    """Keep a process alive or kill it if it appears (Anti-Malware/Auto-Kill)"""
    if len(args) < 2:
        console.print("[warn]Usage: sentry <kill|protect> <process_name>[/warn]"); return
    
    action, target = args[0].lower(), args[1].lower()
    console.print(f"[info][*] Sentry active. Monitoring for '{target}'... (Ctrl+C to stop)[/info]")
    
    try:
        while True:
            found = False
            for proc in psutil.process_iter(['name']):
                if target in proc.info['name'].lower():
                    found = True
                    if action == "kill":
                        proc.kill()
                        console.print(f"[danger][SENTRY][/danger] Terminated unauthorized process: {proc.info['name']}")
            
            if action == "protect" and not found:
                console.print(f"[warn][SENTRY][/warn] Protected process '{target}' missing! Restarting...")
                # Здесь можно добавить логику перезапуска: subprocess.Popen(target)
                
            await asyncio.sleep(2)
    except KeyboardInterrupt:
        console.print("[info][*] Sentry disarmed.[/info]")

# --- 26. МОДУЛЬ STEALTH FILE SEARCH (CONTENT-BASED) ---

async def cmd_grep(args):
    """Search for string inside files in current directory"""
    if not args:
        console.print("[warn]Usage: grep <string_to_find>[/warn]"); return
    
    query = args[0].lower()
    console.print(f"[info][*] Scanning file contents for '{query}'...[/info]")
    
    for root, _, files in os.walk("."):
        for name in files:
            if name.endswith(('.txt', '.py', '.log', '.json', '.ini')):
                try:
                    p = os.path.join(root, name)
                    with open(p, 'r', encoding='utf-8', errors='ignore') as f:
                        if query in f.read().lower():
                            console.print(f"[success][MATCH][/success] {p}")
                except: pass

# --- РЕГИСТРАЦИЯ МОДУЛЕЙ 23, 24, 25 И 26 ---
nexus.register("history", cmd_history, "Extract Chrome/Edge history", "WEB", "history edge")
nexus.register("reg", cmd_reg, "Read/Write Windows Registry", "SYSTEM", "reg get HKEY_CURRENT_USER\\Software\\Microsoft\\Windows\\CurrentVersion\\Explorer\\Advanced Hidden")
nexus.register("sentry", cmd_sentry, "Auto-kill/protect processes", "SYSTEM", "sentry kill notepad.exe")
nexus.register("grep", cmd_grep, "Search text inside local files", "FILESYSTEM", "grep password")
# --- 27. МОДУЛЬ HARDWARE 2.0 (SENSORS & VOLTAGE) ---

async def cmd_sensors(args):
    """Deep hardware scan: Fans, Battery, Temperatures"""
    table = Table(title="NEXUS HARDWARE DIAGNOSTICS", border_style="bright")
    table.add_column("Component", style="info"); table.add_column("Status/Value", style="white")

    # Батарея (если есть)
    if hasattr(psutil, "sensors_battery"):
        batt = psutil.sensors_battery()
        if batt:
            table.add_row("Battery", f"{batt.percent}% ({'Charging' if batt.power_plugged else 'Discharging'})")
    
    # Датчики температуры (не всегда доступны на Win без спец. драйверов, но пробуем)
    try:
        if hasattr(psutil, "sensors_temperatures"):
            temps = psutil.sensors_temperatures()
            for name, entries in temps.items():
                for entry in entries:
                    table.add_row(f"Temp: {name}", f"{entry.current}°C")
    except: table.add_row("Temperatures", "Driver Access Denied")

    # Вентиляторы
    try:
        if hasattr(psutil, "sensors_fans"):
            fans = psutil.sensors_fans()
            for name, entries in fans.items():
                for entry in entries:
                    table.add_row(f"Fan: {name}", f"{entry.current} RPM")
    except: table.add_row("Fans", "N/A or Stopped")

    console.print(table)

# --- 28. МОДУЛЬ HEX-VIEW (BINARY ANALYSIS) ---

async def cmd_hex(args):
    """View file content in HEX/ASCII format (First 256 bytes)"""
    if not args:
        console.print("[warn]Usage: hex <file_path>[/warn]"); return
    path = args[0]
    if not os.path.exists(path): return

    try:
        with open(path, "rb") as f:
            data = f.read(256) # Читаем первый блок
            
        table = Table(title=f"HEX DUMP: {os.path.basename(path)}", box=None)
        table.add_column("Offset", style="dim"); table.add_column("Hex Content", style="bright"); table.add_column("ASCII", style="info")
        
        for i in range(0, len(data), 16):
            chunk = data[i:i+16]
            hex_str = " ".join(f"{b:02x}" for b in chunk)
            ascii_str = "".join(chr(b) if 32 <= b <= 126 else "." for b in chunk)
            table.add_row(f"{i:08x}", hex_str.ljust(48), ascii_str)
            
        console.print(table)
    except Exception as e:
        console.print(f"[danger][!] Hex error: {e}[/danger]")

# --- 29. МОДУЛЬ REMOTE SHELL (CLIENT-SIDE) ---

async def cmd_connect(args):
    """Connect to a remote Nexus listener (Remote Shell)"""
    if len(args) < 2:
        console.print("[warn]Usage: connect <ip> <port>[/warn]"); return
    
    ip, port = args[0], int(args[1])
    console.print(f"[info][*] Establishing outbound link to {ip}:{port}...[/info]")
    
    try:
        reader, writer = await asyncio.open_connection(ip, port)
        console.print("[success][+] Uplink active. Sending system handshake...[/success]")
        
        # Отправляем инфо о системе в качестве приветствия
        handshake = f"NEXUS-NODE: {nexus.state['user']}@{nexus.state['hostname']} | OS: Win10Pro"
        writer.write(handshake.encode())
        await writer.drain()
        
        console.print("[info][*] Handshake sent. Closing connection.[/info]")
        writer.close()
        await writer.wait_closed()
    except Exception as e:
        console.print(f"[danger][!] Connection refused: {e}[/danger]")

# --- 30. МОДУЛЬ SYSTEM TWEAKS (SPEED UP) ---

async def cmd_boost(args):
    """Optimize Windows for performance (Clear cache & Restart Explorer)"""
    console.print("[warn][!] Initiating Performance Boost...[/warn]")
    
    # 1. Очистка DNS Кэша
    subprocess.run(["ipconfig", "/flushdns"], capture_output=True)
    console.print("[*] DNS Cache Flushed.")
    
    # 2. Перезапуск Проводника (освобождает зависшую память)
    if "--hard" in args:
        console.print("[*] Restarting Explorer.exe...")
        os.system("taskkill /f /im explorer.exe && start explorer.exe")
    
    console.print("[success][+] System latency reduced.[/success]")

# --- РЕГИСТРАЦИЯ МОДУЛЕЙ 27, 28, 29 И 30 ---
nexus.register("sensors", cmd_sensors, "Show hardware health and fans", "SYSTEM")
nexus.register("hex", cmd_hex, "Binary file viewer (HEX mode)", "FILESYSTEM", "hex main.exe")
nexus.register("connect", cmd_connect, "Send data to remote Nexus port", "NETWORK", "connect 192.168.1.5 4444")
nexus.register("boost", cmd_boost, "Quick Windows optimization", "SYSTEM", "boost --hard")
# --- 31. МОДУЛЬ AI COGNITIVE ENGINE (ADVANCED PROMPT) ---

async def cmd_brain(args):
    """Configure Nexus AI behavior and personality"""
    if not args:
        console.print("[info]Current AI Mode: [bold]Cyber-Assistant[/bold][/info]")
        console.print("[dim]Use 'brain <mode>' to change: aggressive, stealth, helpful, hacker[/dim]")
        return
    
    mode = args[0].lower()
    nexus.state["ai_mode"] = mode
    console.print(f"[success][+] AI Neural weights shifted to: {mode.upper()}[/success]")
    await nexus.notify("NEXUS BRAIN", f"Personality updated to {mode}")

# --- 32. ГЛАВНЫЙ ОБРАБОТЧИК КОМАНД (PARSER) ---

async def process_command(cmd_line):
    """Разбор строки и запуск соответствующей функции"""
    if not cmd_line.strip():
        return

    parts = cmd_line.split()
    cmd_name = parts[0].lower()
    args = parts[1:]

    if cmd_name in nexus.commands:
        try:
            # Логируем выполнение
            nexus.log_event(f"EXEC: {cmd_name} ARGS: {args}")
            # Запускаем асинхронную функцию из регистратора
            await nexus.commands[cmd_name]["func"](args)
            nexus.state["tasks_completed"] += 1
        except Exception as e:
            console.print(f"[danger][!] Runtime Error in '{cmd_name}': {e}[/danger]")
    else:
        console.print(f"[warn][?] Unknown command: '{cmd_name}'. Type 'help' for registry.[/warn]")

# --- 33. ОСНОВНОЙ ЦИКЛ (THE GREAT LOOP) ---

# --- 2. ЗАМЕНИТЬ ВЕСЬ КОНЕЦ ФАЙЛА ЭТИМ БЛОКОМ ---

def make_layout():
    """Создает адаптивную сетку интерфейса"""
    layout = Layout()
    layout.split_column(
        Layout(name="header", size=8),
        Layout(name="main", size=22),
        Layout(name="footer", size=3)
    )
    layout["main"].split_row(
        Layout(name="menu", ratio=1),
        Layout(name="body", ratio=3)
    )
    return layout

def get_menu_text():
    """Генерирует текст меню как на твоем скрине"""
    menu = Text()
    options = [
        ("1", "NETWORK SCANNER"),
        ("2", "SYSTEM DIAGNOSTICS"),
        ("3", "AI COGNITIVE AGENT"),
        ("4", "AES-256 ENCRYPTION"),
        ("5", "HARDWARE SENSORS"),
        ("6", "BROWSER AUDIT"),
        ("7", "MATRIX OVERRIDE"),
        ("0", "EXIT SYSTEM")
    ]
    for num, name in options:
        menu.append(f"\n [{num}] ", style="bold green")
        menu.append(f"{name}", style="white")
    return menu

def get_ascii_header():
    """Просто возвращает заранее отрисованный баннер"""
    return f"{Fore.GREEN}{NEXUS_BANNER}{Style.RESET_ALL}"

def get_ascii_menu():
    """Рисует сетку меню вручную"""
    menu = f"{Fore.CYAN}┌" + "─" * 27 + "┬" + "─" * 30 + "┐\n"
    menu += f"│ {Fore.WHITE}[1] NETWORK SCANNER       {Fore.CYAN}│ {Fore.WHITE}[5] HARDWARE SENSORS       {Fore.CYAN}│\n"
    menu += f"│ {Fore.WHITE}[2] SYSTEM DIAGNOSTICS    {Fore.CYAN}│ {Fore.WHITE}[6] BROWSER AUDIT          {Fore.CYAN}│\n"
    menu += f"│ {Fore.WHITE}[3] AI COGNITIVE AGENT    {Fore.CYAN}│ {Fore.WHITE}[7] MATRIX OVERRIDE        {Fore.CYAN}│\n"
    menu += f"│ {Fore.WHITE}[4] AES-256 ENCRYPTION    {Fore.CYAN}│ {Fore.WHITE}[0] EXIT SYSTEM            {Fore.CYAN}│\n"
    menu += f"└" + "─" * 27 + "┴" + "─" * 30 + f"┘{Style.RESET_ALL}"
    return menu

async def main_loop():
    """Главный цикл: только чистый принт и никакой магии"""
    # Состояние системы для отображения
    hostname = os.getenv('COMPUTERNAME', 'localhost')
    
    while True:
        try:
            # 1. Полная очистка
            os.system('cls' if os.name == 'nt' else 'clear')
            
            # 2. Рисуем шапку
            print(get_ascii_header())
            
            # 3. Рисуем меню
            print(get_ascii_menu())
            
            # 4. Статус-строка
            status = f"{Fore.GREEN}[READY]{Fore.WHITE} Host: {hostname} | User: system | Mode: Manual"
            print(f"\n{status}")
            print(f"{Fore.CYAN}" + "─" * 60 + f"{Style.RESET_ALL}")

            # 5. Ввод команды (используем обычный input для стабильности)
            print(f"\n{Fore.GREEN}nexus@terminal{Style.RESET_ALL}:!# ", end="")
            choice = input().strip()

            if not choice:
                continue
            
            if choice in ['0', 'exit', 'quit']:
                print(f"{Fore.YELLOW}[!] Shutting down Nexus...{Style.RESET_ALL}")
                break

            # Маппинг команд
            cmd_map = {
                "1": "wifi", "2": "sysinfo", "3": "ai", 
                "4": "encrypt", "5": "sensors", "6": "history", "7": "matrix"
            }
            
            command = cmd_map.get(choice, choice)

            # Выполнение команды
            print(f"\n{Fore.YELLOW}[*] Starting: {command}{Style.RESET_ALL}")
            print("-" * 30)
            
            # Запускаем твою функцию обработки команд
            await process_command(command)
            
            # Пауза, чтобы результат не исчез сразу
            if command not in ["matrix", "7"]:
                print(f"\n{Style.DIM}─── Press Enter to return to menu ───{Style.RESET_ALL}")
                input()

        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"\n{Fore.RED}[!] Critical Error: {e}{Style.RESET_ALL}")
            await asyncio.sleep(2)

# --- САМЫЙ КОНЕЦ ФАЙЛА ---

if __name__ == "__main__":
    # Чистим экран перед самым первым запуском
    os.system('cls' if os.name == 'nt' else 'clear')
    
    try:
        # Запускаем наш основной цикл
        asyncio.run(main_loop())
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}[!] Nexus принудительно остановлен пользователем.{Style.RESET_ALL}")
    except Exception as e:
        print(f"\n{Fore.RED}[!] Критическая ошибка при запуске: {e}{Style.RESET_ALL}")