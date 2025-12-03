# -*- coding: utf-8 -*-
"""
╔═══╗╔╗ ╔╗╔════╗╔════╗╔═══╗ ╔╗    ╔══════╗╔╗╔══════╗╔═════╗╔═══╗ ╔╗
║╔══╝║║ ║║║╔╗╔╗║╚══╗═║║╔══╝ ║║    ╚══╗╔══╝║║╚══╗╔══╝║╔═╗═║║╔══╝ ║║
║╚══╗║║ ║║╚╝║║╚╝  ╔╝╔╝║╚══╗ ║║       ║║   ║║   ║║   ║║ ╚═╝║╚══╗ ║║
║╔══╝║║ ║║  ║║    ╔╝╔╝ ║╔══╝ ║║       ║║   ║║   ║║   ║║ ╔═╗║╔══╝ ║║
║║   ║╚═╝║  ║║   ╔╝═╚═╗║╚══╗ ║╚══╗    ║║   ║║   ║║   ║╚═╝ ║║╚══╗ ║╚══╗
╚╝   ╚═══╝  ╚╝   ╚════╝╚═══╝ ╚═══╝    ╚╝   ╚╝   ╚╝   ╚═══╝╚═══╝ ╚═══╝

✨ ULTIMATE BOT V3.0 - ALL-IN-ONE HOSTING PLATFORM
👑 OWNER: @NEOBLADE70
⚡ BUILD: 2025-ULTRA-PRO
"""

import telebot
from telebot import types
import subprocess
import os
import zipfile
import shutil
import time
import sqlite3
import threading
import sys
import random
import string
import requests
import paramiko
import ast
import socket
import json
import re
import hashlib
import uuid
from datetime import datetime, timedelta
from pathlib import Path
import tempfile
import platform
import psutil
from collections import defaultdict
import logging
import html
import traceback
import mimetypes

# ==========================================
# ⚙️ CONFIGURATION
# ==========================================
TOKEN = '8455118674:AAH6EXHXsS-rZSpfOH73L6wEVytwGq1ke10'
ADMIN_ID = 7723674846
OWNER_USERNAME = "@NEOBLADE70"
LOG_GROUP_ID = -1003458987855
FORCE_CHANNEL_USERNAME = '@NEONBOTS_X_MODS'
FORCE_CHANNEL_LINK = 'https://t.me/NEONBOTS_X_MODS'

# Anti-Spam Configuration
SPAM_LIMIT = 40  # Max requests in 30 seconds
SPAM_WINDOW = 30  # Seconds
BAN_DURATION = 1800  # 30 minutes in seconds
WARNING_LIMIT = 5  # Warnings before ban

# Paths
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, 'user_bots')
CLONE_DIR = os.path.join(BASE_DIR, 'clones')
DB_PATH = os.path.join(BASE_DIR, 'ultimate_bot.db')
REQUIREMENTS_DIR = os.path.join(BASE_DIR, 'requirements')
KALI_DIR = os.path.join(BASE_DIR, 'kali_terminal')
CHAT_DIR = os.path.join(BASE_DIR, 'user_chats')
TEMP_DIR = os.path.join(BASE_DIR, 'temp')

# Ensure Directories
for directory in [UPLOAD_DIR, CLONE_DIR, REQUIREMENTS_DIR, KALI_DIR, CHAT_DIR, TEMP_DIR]:
    os.makedirs(directory, exist_ok=True)

# Globals
DB_LOCK = threading.Lock()
bot = telebot.TeleBot(TOKEN)
action_sessions = {}
running_processes = {}
vps_sessions = {}
kali_sessions = {}
admin_chat_sessions = {}
user_request_count = defaultdict(list)
user_warnings = defaultdict(int)
banned_users = {}
file_upload_sessions = {}
user_processes = defaultdict(dict)

# Kali Linux Tools (Pre-installed)
KALI_TOOLS = {
    "nmap": "Network scanner",
    "sqlmap": "SQL injection tool",
    "metasploit": "Penetration testing",
    "aircrack-ng": "WiFi security",
    "john": "Password cracker",
    "hashcat": "Password recovery",
    "hydra": "Login cracker",
    "wireshark": "Network analyzer",
    "burpsuite": "Web vulnerability scanner",
    "nikto": "Web server scanner",
    "dirb": "Web content scanner",
    "gobuster": "Directory/file brute forcer",
    "whatweb": "Website fingerprinting",
    "dnsenum": "DNS enumeration",
    "theharvester": "Email/domain reconnaissance",
    "recon-ng": "Web reconnaissance",
    "maltego": "Forensics and data mining",
    "setoolkit": "Social engineering toolkit",
    "beef": "Browser exploitation framework",
    "netcat": "Networking utility",
    "tcpdump": "Packet analyzer",
    "ettercap": "Network interceptor"
}

# Hacking Tools Database
PORTS_DB = {
    20: "FTP Data", 21: "FTP Control", 22: "SSH", 23: "Telnet", 25: "SMTP",
    53: "DNS", 69: "TFTP", 80: "HTTP", 110: "POP3", 135: "RPC", 139: "NetBIOS",
    143: "IMAP", 443: "HTTPS", 445: "SMB", 993: "IMAP SSL", 995: "POP3 SSL",
    1433: "MSSQL", 3306: "MySQL", 3389: "RDP", 5432: "PostgreSQL", 5900: "VNC",
    8080: "HTTP Proxy", 8443: "HTTPS Alt", 27017: "MongoDB", 6379: "Redis"
}

ADMIN_PATHS = [
    "admin/", "administrator/", "admin/login.php", "admin_area/", "cpanel/",
    "cms/", "login/", "wp-admin/", "wp-login.php", "panel/", "user/", "auth/",
    "dashboard/", "moderator/", "controlpanel/", "system/", "manage/", "member/",
    "adm/", "account/", "root/", "webadmin/", "sysadmin/"
]

SQL_PAYLOADS = [
    "' OR 1=1 --", "\"' OR 1=1 --", "' OR '1'='1", "admin' --", "admin' #",
    "' UNION SELECT 1,2,3 --", "1' ORDER BY 10--", "1 UNION SELECT null, version() --"
]

XSS_PAYLOADS = [
    "<script>alert(1)</script>", "<img src=x onerror=alert(1)>", 
    "<svg/onload=alert(1)>", "javascript:alert(1)"
]

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/91.0.4472.124 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 Safari/605.1.15",
    "Mozilla/5.0 (Linux; Android 10; SM-G981B) AppleWebKit/537.36 Chrome/80.0.3987.162 Mobile Safari/537.36"
]

# ==========================================
# 🔒 ANTI-SPAM & SECURITY SYSTEM
# ==========================================
def check_spam(user_id):
    """Check if user is spamming"""
    now = time.time()
    
    # Check if banned
    if user_id in banned_users:
        if now < banned_users[user_id]:
            remaining = int((banned_users[user_id] - now) / 60)
            return True, f"🚫 You are banned for {remaining} more minutes"
        else:
            del banned_users[user_id]
    
    # Clean old requests
    user_request_count[user_id] = [t for t in user_request_count[user_id] if now - t < SPAM_WINDOW]
    
    # Add current request
    user_request_count[user_id].append(now)
    
    # Check limit
    if len(user_request_count[user_id]) > SPAM_LIMIT:
        user_warnings[user_id] += 1
        
        if user_warnings[user_id] >= WARNING_LIMIT:
            ban_until = now + BAN_DURATION
            banned_users[user_id] = ban_until
            
            # Log to admin
            log_message = f"""
🚨 USER BANNED FOR SPAMMING
👤 User ID: {user_id}
⏰ Duration: 30 minutes
📊 Requests: {len(user_request_count[user_id])} in {SPAM_WINDOW} seconds
⚠️ Warnings: {user_warnings[user_id]}/{WARNING_LIMIT}
"""
            log_to_group(log_message, user_id=user_id)
            
            # Clear data
            user_warnings[user_id] = 0
            user_request_count[user_id] = []
            
            return True, "🚫 You have been banned for 30 minutes due to excessive requests!"
        else:
            warnings_left = WARNING_LIMIT - user_warnings[user_id]
            return False, f"⚠️ Warning {user_warnings[user_id]}/{WARNING_LIMIT}! Slow down. {warnings_left} more warnings and you'll be banned for 30 minutes."
    
    return False, None

# ==========================================
# 📊 DATABASE MANAGEMENT
# ==========================================
def init_db():
    with DB_LOCK:
        conn = sqlite3.connect(DB_PATH, check_same_thread=False)
        c = conn.cursor()
        
        # Users table
        c.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                first_name TEXT,
                last_name TEXT,
                join_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_active TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_banned INTEGER DEFAULT 0,
                ban_reason TEXT,
                ban_until TIMESTAMP
            )
        ''')
        
        # Subscriptions
        c.execute('''
            CREATE TABLE IF NOT EXISTS subs (
                user_id INTEGER PRIMARY KEY,
                expiry TEXT,
                plan_type TEXT DEFAULT 'FREE'
            )
        ''')
        
        # Credits
        c.execute('''
            CREATE TABLE IF NOT EXISTS credits (
                user_id INTEGER PRIMARY KEY,
                amount INTEGER DEFAULT 0
            )
        ''')
        
        # Keys
        c.execute('''
            CREATE TABLE IF NOT EXISTS keys (
                code TEXT PRIMARY KEY,
                type TEXT,
                value INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Files with detailed info
        c.execute('''
            CREATE TABLE IF NOT EXISTS files (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                filename TEXT,
                file_path TEXT,
                file_type TEXT,
                status TEXT DEFAULT 'stopped',
                pid INTEGER,
                upload_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                requirements TEXT,
                start_time TIMESTAMP,
                auto_start INTEGER DEFAULT 1
            )
        ''')
        
        # VPS
        c.execute('''
            CREATE TABLE IF NOT EXISTS vps (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                name TEXT,
                ip TEXT,
                user TEXT,
                password TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Requirements cache
        c.execute('''
            CREATE TABLE IF NOT EXISTS requirements (
                user_id INTEGER,
                filename TEXT,
                requirements TEXT,
                installed INTEGER DEFAULT 0,
                PRIMARY KEY (user_id, filename)
            )
        ''')
        
        # Admin chats
        c.execute('''
            CREATE TABLE IF NOT EXISTS admin_chats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                admin_id INTEGER,
                user_id INTEGER,
                status TEXT DEFAULT 'active',
                last_message TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                unread INTEGER DEFAULT 0
            )
        ''')
        
        # Messages log
        c.execute('''
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                message TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_from_admin INTEGER DEFAULT 0
            )
        ''')
        
        # Bans history
        c.execute('''
            CREATE TABLE IF NOT EXISTS bans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                admin_id INTEGER,
                reason TEXT,
                duration_minutes INTEGER,
                banned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()

init_db()

# ==========================================
# ⚡ CORE FUNCTIONS
# ==========================================
def get_footer():
    return f"\n\n⚡ Ultimate Bot V3 | 👑 {OWNER_USERNAME}"

def log_to_group(text, file_path=None, user_id=None):
    try:
        if user_id:
            user_info = get_user_info(user_id)
            text = f"👤 User: {user_id} ({user_info})\n" + text
        bot.send_message(LOG_GROUP_ID, text + get_footer())
        if file_path and os.path.exists(file_path):
            with open(file_path, 'rb') as f:
                bot.send_document(LOG_GROUP_ID, f, caption=f"📄 File Log\n{get_footer()}")
    except Exception as e:
        print(f"Log error: {e}")

def log_user(message):
    with DB_LOCK:
        conn = sqlite3.connect(DB_PATH)
        conn.execute('''
            INSERT OR REPLACE INTO users 
            (user_id, username, first_name, last_name, last_active) 
            VALUES (?, ?, ?, ?, ?)
        ''', (
            message.from_user.id,
            message.from_user.username,
            message.from_user.first_name,
            message.from_user.last_name,
            datetime.now().isoformat()
        ))
        conn.commit()
        conn.close()

def get_user_info(user_id):
    """Get user info for logging"""
    with DB_LOCK:
        conn = sqlite3.connect(DB_PATH)
        user = conn.execute('SELECT username, first_name FROM users WHERE user_id=?', (user_id,)).fetchone()
        conn.close()
    
    if user:
        username, first_name = user
        return f"{first_name} (@{username})" if username else first_name
    return f"ID: {user_id}"

def is_premium(uid):
    if uid == ADMIN_ID: 
        return True
    with DB_LOCK:
        conn = sqlite3.connect(DB_PATH)
        res = conn.execute('SELECT expiry FROM subs WHERE user_id=?', (uid,)).fetchone()
        conn.close()
    if res:
        return datetime.fromisoformat(res[0]) > datetime.now()
    return False

def get_credits(uid):
    with DB_LOCK:
        conn = sqlite3.connect(DB_PATH)
        res = conn.execute('SELECT amount FROM credits WHERE user_id=?', (uid,)).fetchone()
        conn.close()
    return res[0] if res else 0

def check_join(uid):
    if uid == ADMIN_ID: 
        return True
    try:
        stat = bot.get_chat_member(FORCE_CHANNEL_USERNAME, uid).status
        if stat in ['creator', 'administrator', 'member', 'restricted']: 
            return True
    except Exception as e:
        print(f"Check join error: {e}")
    return False

def detect_file_type(filename):
    """Detect file type from extension"""
    ext = os.path.splitext(filename)[1].lower()
    
    file_types = {
        '.py': 'python',
        '.php': 'php',
        '.html': 'html',
        '.htm': 'html',
        '.js': 'javascript',
        '.css': 'css',
        '.c': 'c',
        '.cpp': 'cpp',
        '.txt': 'text',
        '.json': 'json',
        '.xml': 'xml',
        '.zip': 'zip',
        '.tar': 'archive',
        '.gz': 'archive',
        '.sh': 'shell',
        '.md': 'markdown'
    }
    
    return file_types.get(ext, 'other')

def install_requirements(requirements_text, user_id, filename):
    """Install requirements from text"""
    try:
        # Create temp requirements file
        temp_req_file = os.path.join(TEMP_DIR, f"{user_id}_{filename}_requirements.txt")
        with open(temp_req_file, 'w') as f:
            f.write(requirements_text)
        
        # Install
        result = subprocess.run(
            [sys.executable, '-m', 'pip', 'install', '-r', temp_req_file],
            capture_output=True,
            text=True,
            timeout=300
        )
        
        # Cleanup
        if os.path.exists(temp_req_file):
            os.remove(temp_req_file)
        
        if result.returncode == 0:
            return True, "✅ Requirements installed successfully!"
        else:
            return False, f"❌ Installation failed:\n{result.stderr[:500]}"
            
    except subprocess.TimeoutExpired:
        return False, "❌ Installation timeout!"
    except Exception as e:
        return False, f"❌ Error: {str(e)[:500]}"

def extract_imports_from_code(code):
    """Extract imports from Python code"""
    try:
        imports = set()
        
        # Parse with AST
        try:
            tree = ast.parse(code)
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for n in node.names:
                        imports.add(n.name.split('.')[0])
                elif isinstance(node, ast.ImportFrom):
                    if node.module:
                        imports.add(node.module.split('.')[0])
        except:
            pass
        
        # Also use regex for better detection
        import_patterns = [
            r'^\s*import\s+(\w+)',
            r'^\s*from\s+(\w+)',
            r'^\s*try:\s*.*?import\s+(\w+)',
            r'^\s*except.*?import\s+(\w+)'
        ]
        
        for pattern in import_patterns:
            for match in re.finditer(pattern, code, re.MULTILINE | re.DOTALL):
                imports.add(match.group(1))
        
        # Remove built-in modules
        builtin_modules = set(sys.builtin_module_names)
        imports = [imp for imp in imports if imp not in builtin_modules and imp and not imp.startswith('_')]
        
        return list(set(imports))
        
    except Exception as e:
        print(f"Import extraction error: {e}")
        return []

def auto_install_modules(file_path, user_id, filename):
    """Auto install modules for Python files"""
    try:
        if not os.path.exists(file_path) or not file_path.endswith('.py'):
            return
        
        # Read file
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        
        # Extract imports
        imports = extract_imports_from_code(content)
        
        if not imports:
            return
        
        # Create requirements.txt
        req_text = "\n".join(sorted(imports))
        req_file = os.path.join(os.path.dirname(file_path), "requirements.txt")
        
        with open(req_file, 'w') as f:
            f.write(req_text)
        
        # Save to database
        with DB_LOCK:
            conn = sqlite3.connect(DB_PATH)
            conn.execute('''
                INSERT OR REPLACE INTO requirements 
                (user_id, filename, requirements) 
                VALUES (?, ?, ?)
            ''', (user_id, filename, req_text))
            conn.commit()
            conn.close()
        
        # Try to install
        success, message = install_requirements(req_text, user_id, filename)
        
        if success:
            log_to_group(f"✅ Auto-installed modules for {filename}\n👤 User: {user_id}", user_id=user_id)
        else:
            log_to_group(f"⚠️ Module install issues for {filename}\n👤 User: {user_id}\nError: {message[:200]}", user_id=user_id)
            
    except Exception as e:
        print(f"Auto-install error: {e}")

def compile_c_to_binary(c_file_path, output_name=None):
    """Compile C/C++ file to binary"""
    try:
        if not output_name:
            output_name = os.path.basename(c_file_path).replace('.c', '').replace('.cpp', '')
        
        temp_dir = tempfile.mkdtemp(dir=TEMP_DIR)
        binary_path = os.path.join(temp_dir, output_name)
        
        # Determine compiler
        if c_file_path.endswith('.cpp'):
            compiler = 'g++'
        else:
            compiler = 'gcc'
        
        # Compile command
        compile_cmd = [compiler, c_file_path, '-o', binary_path]
        
        # Try to compile
        result = subprocess.run(
            compile_cmd,
            capture_output=True,
            text=True,
            timeout=120
        )
        
        if result.returncode == 0 and os.path.exists(binary_path):
            # Make executable
            os.chmod(binary_path, 0o755)
            return binary_path, None
        else:
            return None, result.stderr
        
    except subprocess.TimeoutExpired:
        return None, "Compilation timeout"
    except Exception as e:
        return None, str(e)

def start_file_process(user_id, file_path, filename, file_type):
    """Start a file process automatically"""
    try:
        user_dir = os.path.dirname(file_path)
        
        if file_type == 'python':
            # Auto-install modules first
            auto_install_modules(file_path, user_id, filename)
            
            # Start Python file
            log_file = file_path + '.log'
            with open(log_file, 'w') as log_f:
                proc = subprocess.Popen(
                    [sys.executable, file_path],
                    cwd=user_dir,
                    stdout=log_f,
                    stderr=log_f,
                    stdin=subprocess.PIPE,
                    start_new_session=True
                )
            
            pid = proc.pid
            
        elif file_type in ['php', 'html', 'javascript']:
            # For web files, mark as hosted
            pid = 0
            
        elif file_type == 'c' or file_type == 'cpp':
            # Compile and run C/C++ files
            binary_path, error = compile_c_to_binary(file_path)
            
            if binary_path:
                log_file = file_path + '.log'
                with open(log_file, 'w') as log_f:
                    proc = subprocess.Popen(
                        [binary_path],
                        cwd=user_dir,
                        stdout=log_f,
                        stderr=log_f,
                        stdin=subprocess.PIPE,
                        start_new_session=True
                    )
                pid = proc.pid
            else:
                pid = -1  # Compilation failed
                
        else:
            # For other files, just mark as hosted
            pid = 0
        
        # Update database
        with DB_LOCK:
            conn = sqlite3.connect(DB_PATH)
            conn.execute('''
                UPDATE files 
                SET status=?, pid=?, start_time=?
                WHERE user_id=? AND filename=?
            ''', ('running' if pid > 0 else 'hosted', pid if pid != -1 else None, 
                  datetime.now().isoformat() if pid > 0 else None, 
                  user_id, filename))
            conn.commit()
            conn.close()
        
        # Store process if running
        if pid > 0:
            if user_id not in user_processes:
                user_processes[user_id] = {}
            user_processes[user_id][filename] = proc
            
            log_to_group(f"🚀 FILE AUTO-STARTED\n📄 {filename}\n👤 User: {user_id}\n⚡ PID: {pid}\n📁 Type: {file_type}", user_id=user_id)
        
        return pid > 0
        
    except Exception as e:
        print(f"Start process error: {e}")
        return False

# ==========================================
# 🏠 MAIN DASHBOARD
# ==========================================
@bot.message_handler(commands=['start', 'help'])
def start(m):
    # Check spam
    is_spam, warning = check_spam(m.from_user.id)
    if is_spam:
        return bot.send_message(m.chat.id, warning)
    
    log_user(m)
    
    if not check_join(m.from_user.id):
        mk = types.InlineKeyboardMarkup()
        mk.add(types.InlineKeyboardButton("📢 Join Channel", url=FORCE_CHANNEL_LINK))
        mk.add(types.InlineKeyboardButton("✅ Verify Join", callback_data="check_join"))
        return bot.send_message(
            m.chat.id, 
            f"🔒 ACCESS REQUIRED\n\nYou must join {FORCE_CHANNEL_USERNAME} to use the bot.", 
            reply_markup=mk
        )
    
    dashboard(m)

@bot.callback_query_handler(func=lambda c: c.data == "check_join")
def cb_join(c):
    if check_join(c.from_user.id):
        bot.delete_message(c.message.chat.id, c.message.message_id)
        dashboard(c.message)
    else:
        bot.answer_callback_query(c.id, "❌ You haven't joined yet!", show_alert=True)

def dashboard(m):
    uid = m.from_user.id
    status = "👑 PREMIUM" if is_premium(uid) else "👤 FREE"
    credits = get_credits(uid)
    
    # Get file count
    with DB_LOCK:
        conn = sqlite3.connect(DB_PATH)
        file_count = conn.execute('SELECT COUNT(*) FROM files WHERE user_id=?', (uid,)).fetchone()[0]
        running_count = conn.execute('SELECT COUNT(*) FROM files WHERE user_id=? AND status="running"', (uid,)).fetchone()[0]
        conn.close()
    
    txt = f"""
👋 Welcome, {m.from_user.first_name}!
┌─────────────────────────────
├ 🆔 ID: `{uid}`
├ 🎯 Plan: {status}
├ 💰 Credits: {credits}
├ 📦 Files: {file_count} ({running_count} running)
└─────────────────────────────

⚡ MAIN FEATURES:

📤 Upload File:
• Auto-start after upload
• Supports: .py, .php, .html, .js, .css, .c, .cpp, .zip
• Auto module installation

🛠️ Kali Terminal:
• Linux terminal with 20+ hacking tools
• Git clone, storage permissions
• Full system access

🔧 Tools:
• C to Binary compiler
• Requirements.txt manager
• Hacking tools suite

💬 Admin Chat:
• Direct chat with admin
• View all user messages

👑 Admin Panel:
• User management
• Ban/unban users
• Broadcast messages
• View all files

{get_footer()}
"""
    mk = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    mk.add("📤 Upload File", "📁 Manage Files")
    mk.add("🛠️ Kali Terminal", "🔧 Hacking Tools")
    mk.add("💬 Chat Support", "💰 Credits & Pricing")
    
    if uid == ADMIN_ID:
        mk.add("👑 Admin Panel", "📊 Statistics")
    else:
        mk.add("⚙️ Settings", "📞 Contact")
    
    bot.send_message(m.chat.id, txt, reply_markup=mk, parse_mode='Markdown')

# ==========================================
# 📤 AUTO-START FILE UPLOAD SYSTEM
# ==========================================
@bot.message_handler(func=lambda m: m.text == "📤 Upload File")
def upload_ask(m):
    is_spam, warning = check_spam(m.from_user.id)
    if is_spam:
        return bot.send_message(m.chat.id, warning)
    
    file_upload_sessions[m.from_user.id] = "awaiting_file"
    
    txt = """
📤 FILE UPLOAD SYSTEM
────────────────────
Send any file to upload and auto-start:

✅ Supported formats:
• Python (.py) - Auto-install modules
• PHP (.php) - Web hosting
• HTML/CSS/JS - Website files
• C/C++ (.c, .cpp) - Auto-compile to binary
• Zip (.zip) - Auto-extract & start all files
• Text/config files

⚡ Auto Features:
• Files start immediately after upload
• Modules auto-installed for Python
• C files auto-compiled to binary
• Zip files auto-extracted

📝 Note: Free users limited to 3 files
"""
    
    bot.reply_to(m, txt)

@bot.message_handler(content_types=['document'])
def handle_document(m):
    uid = m.from_user.id
    
    # Check if user is in upload mode
    if uid not in file_upload_sessions:
        return
    
    # Check spam
    is_spam, warning = check_spam(uid)
    if is_spam:
        del file_upload_sessions[uid]
        return bot.send_message(m.chat.id, warning)
    
    # Check limits for free users
    if not is_premium(uid):
        with DB_LOCK:
            conn = sqlite3.connect(DB_PATH)
            file_count = conn.execute('SELECT COUNT(*) FROM files WHERE user_id=?', (uid,)).fetchone()[0]
            conn.close()
        
        if file_count >= 3:
            del file_upload_sessions[uid]
            return bot.reply_to(m, "❌ Free limit reached (3 files). Upgrade to premium for unlimited!")
    
    fname = m.document.file_name
    file_type = detect_file_type(fname)
    
    if file_type == 'other':
        del file_upload_sessions[uid]
        return bot.reply_to(m, f"❌ Unsupported file type: {fname}")
    
    msg = bot.reply_to(m, f"⏬ Downloading {fname}...")
    
    try:
        # Create user directory
        user_dir = os.path.join(UPLOAD_DIR, str(uid))
        os.makedirs(user_dir, exist_ok=True)
        
        # Download file
        file_info = bot.get_file(m.document.file_id)
        downloaded = bot.download_file(file_info.file_path)
        
        file_path = os.path.join(user_dir, fname)
        with open(file_path, 'wb') as f:
            f.write(downloaded)
        
        # Log upload
        log_to_group(f"📤 FILE UPLOAD\n📄 {fname}\n👤 User: {uid}\n📁 Type: {file_type}", user_id=uid)
        
        # Handle based on file type
        if file_type == 'zip':
            handle_zip_file(uid, file_path, msg)
        elif file_type in ['c', 'cpp']:
            handle_c_file(uid, file_path, fname, msg)
        else:
            handle_regular_file(uid, file_path, fname, file_type, msg)
        
    except Exception as e:
        bot.edit_message_text(f"❌ Upload error: {str(e)[:200]}", m.chat.id, msg.message_id)
        if uid in file_upload_sessions:
            del file_upload_sessions[uid]

def handle_zip_file(uid, zip_path, msg):
    """Extract and process zip file"""
    try:
        extract_dir = os.path.join(UPLOAD_DIR, str(uid), os.path.splitext(os.path.basename(zip_path))[0])
        os.makedirs(extract_dir, exist_ok=True)
        
        bot.edit_message_text("📦 Extracting ZIP file...", msg.chat.id, msg.message_id)
        
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_dir)
        
        # Find and start main files
        main_files = []
        for root, dirs, files in os.walk(extract_dir):
            for file in files:
                file_ext = os.path.splitext(file)[1].lower()
                if file_ext in ['.py', '.php', '.html', '.htm', '.c', '.cpp']:
                    full_path = os.path.join(root, file)
                    rel_path = os.path.relpath(full_path, os.path.join(UPLOAD_DIR, str(uid)))
                    main_files.append((full_path, file, detect_file_type(file)))
        
        if not main_files:
            bot.edit_message_text("✅ ZIP extracted but no startable files found.", msg.chat.id, msg.message_id)
            return
        
        # Save to database
        for file_path, filename, ftype in main_files:
            with DB_LOCK:
                conn = sqlite3.connect(DB_PATH)
                conn.execute('''
                    INSERT INTO files (user_id, filename, file_path, file_type, status)
                    VALUES (?, ?, ?, ?, ?)
                ''', (uid, filename, file_path, ftype, 'stopped'))
                conn.commit()
                conn.close()
        
        bot.edit_message_text(f"✅ ZIP extracted!\n📁 Found {len(main_files)} main files\n\n🚀 Starting files...", msg.chat.id, msg.message_id)
        
        # Start each file
        started_count = 0
        for file_path, filename, ftype in main_files[:10]:  # Limit to 10 files
            if start_file_process(uid, file_path, filename, ftype):
                started_count += 1
        
        time.sleep(2)
        bot.send_message(
            msg.chat.id,
            f"🎉 {started_count}/{len(main_files)} files started successfully!\n\nCheck '📁 Manage Files' for status and logs."
        )
        
    except zipfile.BadZipFile:
        bot.edit_message_text("❌ Invalid ZIP file", msg.chat.id, msg.message_id)
    except Exception as e:
        bot.edit_message_text(f"❌ ZIP error: {str(e)[:200]}", msg.chat.id, msg.message_id)
    finally:
        if uid in file_upload_sessions:
            del file_upload_sessions[uid]

def handle_c_file(uid, c_path, fname, msg):
    """Handle C/C++ file compilation"""
    try:
        bot.edit_message_text("🔧 Compiling file...", msg.chat.id, msg.message_id)
        
        binary_path, error = compile_c_to_binary(c_path)
        
        if binary_path and os.path.exists(binary_path):
            # Save original file to database
            with DB_LOCK:
                conn = sqlite3.connect(DB_PATH)
                conn.execute('''
                    INSERT INTO files (user_id, filename, file_path, file_type, status)
                    VALUES (?, ?, ?, ?, ?)
                ''', (uid, fname, c_path, detect_file_type(fname), 'stopped'))
                conn.commit()
                conn.close()
            
            # Save binary file info
            binary_name = os.path.basename(binary_path)
            with DB_LOCK:
                conn = sqlite3.connect(DB_PATH)
                conn.execute('''
                    INSERT INTO files (user_id, filename, file_path, file_type, status)
                    VALUES (?, ?, ?, ?, ?)
                ''', (uid, binary_name, binary_path, 'binary', 'stopped'))
                conn.commit()
                conn.close()
            
            # Start the binary
            if start_file_process(uid, binary_path, binary_name, 'binary'):
                bot.edit_message_text(f"✅ Compiled and started!\n📄 {fname} → {binary_name}", msg.chat.id, msg.message_id)
            else:
                bot.edit_message_text(f"✅ Compiled but failed to start\n📄 {fname} → {binary_name}", msg.chat.id, msg.message_id)
            
            # Send binary file to user
            with open(binary_path, 'rb') as f:
                bot.send_document(
                    msg.chat.id,
                    f,
                    caption=f"⚡ Compiled binary: {binary_name}"
                )
        else:
            bot.edit_message_text(f"❌ Compilation failed:\n{error[:500]}", msg.chat.id, msg.message_id)
            
    except Exception as e:
        bot.edit_message_text(f"❌ Error: {str(e)[:200]}", msg.chat.id, msg.message_id)
    finally:
        if uid in file_upload_sessions:
            del file_upload_sessions[uid]

def handle_regular_file(uid, file_path, fname, file_type, msg):
    """Handle regular files"""
    try:
        # Save to database
        with DB_LOCK:
            conn = sqlite3.connect(DB_PATH)
            conn.execute('''
                INSERT INTO files (user_id, filename, file_path, file_type, status)
                VALUES (?, ?, ?, ?, ?)
            ''', (uid, fname, file_path, file_type, 'stopped'))
            conn.commit()
            conn.close()
        
        bot.edit_message_text(f"✅ {fname} saved!\n\n🚀 Starting file...", msg.chat.id, msg.message_id)
        
        # Start the file
        if start_file_process(uid, file_path, fname, file_type):
            time.sleep(1)
            bot.send_message(
                msg.chat.id,
                f"🎉 {fname} started successfully!\n\nCheck '📁 Manage Files' for logs and control."
            )
        else:
            bot.send_message(
                msg.chat.id,
                f"⚠️ {fname} saved but couldn't start automatically.\n\nCheck '📁 Manage Files' to start manually."
            )
        
    except Exception as e:
        bot.edit_message_text(f"❌ Error: {str(e)[:200]}", msg.chat.id, msg.message_id)
    finally:
        if uid in file_upload_sessions:
            del file_upload_sessions[uid]

# ==========================================
# 📁 FILE MANAGEMENT
# ==========================================
@bot.message_handler(func=lambda m: m.text == "📁 Manage Files")
def manage_files(m):
    uid = m.from_user.id
    is_spam, warning = check_spam(uid)
    if is_spam:
        return bot.send_message(m.chat.id, warning)
    
    with DB_LOCK:
        conn = sqlite3.connect(DB_PATH)
        files = conn.execute('''
            SELECT id, filename, file_type, status, upload_time, pid 
            FROM files 
            WHERE user_id=? 
            ORDER BY upload_time DESC
            LIMIT 20
        ''', (uid,)).fetchall()
        conn.close()
    
    if not files:
        return bot.reply_to(m, "📭 No files uploaded yet.")
    
    txt = f"📁 Your Files ({len(files)}):\n\n"
    mk = types.InlineKeyboardMarkup(row_width=2)
    
    for file_id, fname, ftype, status, upload_time, pid in files:
        status_icon = "🟢" if status == 'running' else "🔴" if status == 'stopped' else "🌐"
        short_name = fname[:20] + "..." if len(fname) > 20 else fname
        btn_text = f"{status_icon} {short_name}"
        mk.add(types.InlineKeyboardButton(btn_text, callback_data=f"file_{file_id}"))
    
    mk.add(types.InlineKeyboardButton("📊 All Files Info", callback_data="all_files_info"))
    mk.add(types.InlineKeyboardButton("🧹 Clear Inactive", callback_data="clear_inactive"))
    mk.add(types.InlineKeyboardButton("🔄 Refresh", callback_data="refresh_files"))
    
    bot.reply_to(m, txt, reply_markup=mk)

@bot.callback_query_handler(func=lambda c: c.data.startswith("file_"))
def file_detail(c):
    file_id = int(c.data.split("_")[1])
    
    with DB_LOCK:
        conn = sqlite3.connect(DB_PATH)
        file_info = conn.execute('''
            SELECT filename, file_path, file_type, status, pid, upload_time, start_time, requirements
            FROM files 
            WHERE id=?
        ''', (file_id,)).fetchone()
        conn.close()
    
    if not file_info:
        return bot.answer_callback_query(c.id, "❌ File not found!")
    
    fname, fpath, ftype, status, pid, upload_time, start_time, req = file_info
    
    # Get file info
    size = "N/A"
    if os.path.exists(fpath):
        size = f"{os.path.getsize(fpath) / 1024:.1f} KB"
    
    # Format text
    text = f"""
📄 File: {fname}
📁 Type: {ftype}
⚡ Status: {status}
📊 Size: {size}
🆔 PID: {pid if pid else 'N/A'}
⏰ Uploaded: {upload_time[:19]}
"""
    
    if start_time:
        text += f"🚀 Started: {start_time[:19]}\n"
    
    if req:
        text += f"📦 Requirements: {len(req.split())} modules\n"
    
    mk = types.InlineKeyboardMarkup(row_width=2)
    
    # Action buttons
    if status == 'stopped':
        if ftype in ['python', 'c', 'cpp', 'binary']:
            mk.add(types.InlineKeyboardButton("🚀 Start", callback_data=f"start_{file_id}"))
    elif status == 'running':
        mk.add(types.InlineKeyboardButton("⏹️ Stop", callback_data=f"stop_{file_id}"))
    
    # Info buttons
    mk.add(
        types.InlineKeyboardButton("📋 Logs", callback_data=f"logs_{file_id}"),
        types.InlineKeyboardButton("📝 Edit", callback_data=f"edit_{file_id}")
    )
    
    if req:
        mk.add(types.InlineKeyboardButton("📦 Requirements", callback_data=f"req_{file_id}"))
    
    # File operations
    mk.add(
        types.InlineKeyboardButton("📥 Download", callback_data=f"download_{file_id}"),
        types.InlineKeyboardButton("🗑️ Delete", callback_data=f"delete_{file_id}")
    )
    
    mk.add(types.InlineKeyboardButton("🔙 Back", callback_data="back_to_files"))
    
    bot.edit_message_text(text, c.message.chat.id, c.message.message_id, reply_markup=mk)

@bot.callback_query_handler(func=lambda c: c.data == "back_to_files")
def back_to_files(c):
    manage_files(c.message)

@bot.callback_query_handler(func=lambda c: c.data.startswith("start_"))
def start_file(c):
    file_id = int(c.data.split("_")[1])
    
    with DB_LOCK:
        conn = sqlite3.connect(DB_PATH)
        file_info = conn.execute('SELECT user_id, filename, file_path, file_type FROM files WHERE id=?', (file_id,)).fetchone()
        conn.close()
    
    if not file_info:
        return bot.answer_callback_query(c.id, "❌ File not found!")
    
    uid, fname, fpath, ftype = file_info
    
    if not os.path.exists(fpath):
        return bot.answer_callback_query(c.id, "❌ File missing!")
    
    bot.answer_callback_query(c.id, "🚀 Starting file...")
    
    # Start the file
    if start_file_process(uid, fpath, fname, ftype):
        bot.send_message(c.message.chat.id, f"✅ {fname} started!")
    else:
        bot.send_message(c.message.chat.id, f"❌ Failed to start {fname}")

@bot.callback_query_handler(func=lambda c: c.data.startswith("stop_"))
def stop_file(c):
    file_id = int(c.data.split("_")[1])
    
    with DB_LOCK:
        conn = sqlite3.connect(DB_PATH)
        file_info = conn.execute('SELECT user_id, filename, pid FROM files WHERE id=?', (file_id,)).fetchone()
        
        if file_info:
            uid, fname, pid = file_info
            
            # Stop process
            if uid in user_processes and fname in user_processes[uid]:
                try:
                    user_processes[uid][fname].terminate()
                    del user_processes[uid][fname]
                except:
                    pass
            
            # Kill by PID
            if pid:
                try:
                    os.kill(pid, 9)
                except:
                    pass
            
            # Update database
            conn.execute('UPDATE files SET status=?, pid=NULL, start_time=NULL WHERE id=?', ('stopped', file_id))
            conn.commit()
        
        conn.close()
    
    bot.answer_callback_query(c.id, "⏹️ File stopped")
    bot.send_message(c.message.chat.id, f"🛑 {fname} stopped!")

@bot.callback_query_handler(func=lambda c: c.data.startswith("logs_"))
def show_logs(c):
    file_id = int(c.data.split("_")[1])
    
    with DB_LOCK:
        conn = sqlite3.connect(DB_PATH)
        file_info = conn.execute('SELECT filename, file_path FROM files WHERE id=?', (file_id,)).fetchone()
        conn.close()
    
    if not file_info:
        return bot.answer_callback_query(c.id, "❌ File not found!")
    
    fname, fpath = file_info
    log_file = fpath + '.log'
    
    if os.path.exists(log_file):
        try:
            # Read last 100 lines
            with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()[-100:]
            
            log_text = ''.join(lines)
            
            if len(log_text) > 3000:
                log_text = "..." + log_text[-3000:]
            
            if not log_text.strip():
                log_text = "No logs yet."
            
            # Send as message or file
            if len(log_text) < 2000:
                bot.send_message(
                    c.message.chat.id,
                    f"📋 Logs for {fname}:\n```\n{log_text}\n```",
                    parse_mode='Markdown'
                )
            else:
                with open(log_file, 'rb') as f:
                    bot.send_document(c.message.chat.id, f, caption=f"📋 Logs: {fname}")
                    
        except Exception as e:
            bot.send_message(c.message.chat.id, f"❌ Error reading logs: {str(e)[:200]}")
    else:
        bot.send_message(c.message.chat.id, f"📭 No logs found for {fname}")

# ==========================================
# 🛠️ KALI LINUX TERMINAL
# ==========================================
@bot.message_handler(func=lambda m: m.text == "🛠️ Kali Terminal")
def kali_terminal(m):
    uid = m.from_user.id
    is_spam, warning = check_spam(uid)
    if is_spam:
        return bot.send_message(m.chat.id, warning)
    
    if not is_premium(uid):
        return bot.reply_to(m, "👑 Premium feature! Upgrade to use Kali Terminal.")
    
    # Create user's kali directory
    user_kali_dir = os.path.join(KALI_DIR, str(uid))
    os.makedirs(user_kali_dir, exist_ok=True)
    
    # Initialize kali session
    kali_sessions[uid] = {
        'cwd': user_kali_dir,
        'history': [],
        'tools': KALI_TOOLS,
        'session_start': time.time()
    }
    
    text = f"""
🛠️ KALI LINUX TERMINAL
────────────────────
📍 Directory: {user_kali_dir}
⏰ Session: {time.ctime()}
⚡ Available Tools: {len(KALI_TOOLS)}

📋 Quick Commands:
• ls - List files
• cd [dir] - Change directory  
• pwd - Show current directory
• cat [file] - View file
• nano [file] - Edit file
• git clone [url] - Clone repo
• pip install [package] - Install
• apt-get update - Update packages
• python [file.py] - Run Python
• ./[binary] - Run executable

🔧 Top Hacking Tools:
"""
    
    # List some tools
    tools_list = list(KALI_TOOLS.items())[:10]
    for i, (tool, desc) in enumerate(tools_list, 1):
        text += f"{i}. {tool}: {desc}\n"
    
    text += f"\n📁 Storage: {sum(os.path.getsize(os.path.join(user_kali_dir, f)) for f in os.listdir(user_kali_dir) if os.path.isfile(os.path.join(user_kali_dir, f))) / 1024:.1f} KB\n"
    text += "\nType any Linux command below:"
    
    mk = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=3)
    mk.add("📁 ls -la", "🗂️ pwd", "🔄 cd ..")
    mk.add("🔍 cat", "📝 nano", "🐱 git clone")
    mk.add("📦 pip install", "⚙️ apt-get", "🐍 python")
    mk.add("🔧 tools", "📋 history", "🆘 help")
    mk.add("🚪 Exit Terminal", "🧹 Clear Screen")
    
    bot.send_message(m.chat.id, text, reply_markup=mk, parse_mode='Markdown')

@bot.message_handler(func=lambda m: m.from_user.id in kali_sessions)
def handle_kali_command(m):
    uid = m.from_user.id
    command = m.text.strip()
    
    if command == "🚪 Exit Terminal":
        if uid in kali_sessions:
            del kali_sessions[uid]
        bot.send_message(m.chat.id, "👋 Exited Kali Terminal", reply_markup=types.ReplyKeyboardRemove())
        return dashboard(m)
    
    elif command == "🧹 Clear Screen":
        bot.send_message(m.chat.id, "🧹 Screen cleared. Type next command.")
        return
    
    elif command == "🔧 tools":
        tools_text = "🛠️ Available Hacking Tools:\n\n"
        for tool, desc in KALI_TOOLS.items():
            tools_text += f"• {tool}: {desc}\n"
        
        if len(tools_text) > 4000:
            with open("tools_list.txt", "w") as f:
                f.write(tools_text)
            with open("tools_list.txt", "rb") as f:
                bot.send_document(m.chat.id, f, caption="Hacking Tools List")
        else:
            bot.reply_to(m, tools_text)
        return
    
    elif command == "📋 history":
        session = kali_sessions[uid]
        history_text = "📋 Command History:\n\n"
        for i, cmd in enumerate(session['history'][-20:], 1):
            history_text += f"{i}. {cmd}\n"
        bot.reply_to(m, history_text)
        return
    
    elif command == "🆘 help":
        help_text = """
🆘 KALI TERMINAL HELP
──────────────────
• All standard Linux commands work
• Git, pip, apt-get supported
• Upload files to current directory
• Download files with scp/sftp
• Use hacking tools by name
• Session persists until exit
• Max command time: 60 seconds
"""
        bot.reply_to(m, help_text)
        return
    
    session = kali_sessions[uid]
    cwd = session['cwd']
    
    # Save to history
    session['history'].append(command)
    
    try:
        # Handle special commands
        if command.startswith('cd '):
            new_dir = command[3:].strip()
            if new_dir == '..':
                cwd = os.path.dirname(cwd)
            elif new_dir == '~':
                cwd = os.path.join(KALI_DIR, str(uid))
            else:
                new_path = os.path.join(cwd, new_dir)
                if os.path.exists(new_path) and os.path.isdir(new_path):
                    cwd = new_path
                else:
                    raise Exception(f"Directory not found: {new_dir}")
            
            session['cwd'] = cwd
            output = f"Changed directory to: {cwd}"
            
        elif command in ['ls', 'ls -la', 'ls -l', 'ls -a']:
            items = os.listdir(cwd)
            detailed = []
            for item in items:
                item_path = os.path.join(cwd, item)
                if os.path.isdir(item_path):
                    detailed.append(f"📁 {item}/")
                else:
                    size = os.path.getsize(item_path) if os.path.exists(item_path) else 0
                    detailed.append(f"📄 {item} ({size} bytes)")
            output = "\n".join(detailed) if detailed else "(empty directory)"
            
        elif command == 'pwd':
            output = cwd
            
        elif command.startswith('cat '):
            file_path = os.path.join(cwd, command[4:].strip())
            if os.path.exists(file_path) and os.path.isfile(file_path):
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read(5000)  # Limit to 5000 chars
                    output = content if content else "(empty file)"
            else:
                output = f"File not found: {file_path}"
                
        elif command.startswith('git clone '):
            url = command[10:].strip()
            output = f"Cloning repository: {url}\n"
            
            # Try actual git clone
            try:
                result = subprocess.run(
                    ['git', 'clone', url],
                    cwd=cwd,
                    capture_output=True,
                    text=True,
                    timeout=60
                )
                output += result.stdout
                if result.stderr:
                    output += f"\nErrors:\n{result.stderr}"
            except Exception as e:
                output += f"Git error: {str(e)}"
            
        elif command.startswith('pip install '):
            package = command[12:].strip()
            output = f"Installing package: {package}\n"
            
            try:
                result = subprocess.run(
                    [sys.executable, '-m', 'pip', 'install', package],
                    capture_output=True,
                    text=True,
                    timeout=120
                )
                output += result.stdout
                if result.returncode != 0:
                    output += f"\nErrors:\n{result.stderr}"
            except Exception as e:
                output += f"Pip error: {str(e)}"
                
        elif command in KALI_TOOLS:
            output = f"""
🔧 {command.upper()} - {KALI_TOOLS[command]}
────────────────────────────
This is a simulation of the {command} tool.

In real Kali Linux, you would use:
  {command} [options] [target]

Example commands:
• {command} --help
• {command} --version
• {command} -h

Tool description: {KALI_TOOLS[command]}
"""
            
        else:
            # Try to execute as shell command
            try:
                result = subprocess.run(
                    command,
                    shell=True,
                    cwd=cwd,
                    capture_output=True,
                    text=True,
                    timeout=30,
                    encoding='utf-8',
                    errors='ignore'
                )
                output = result.stdout if result.stdout else result.stderr
                if not output.strip():
                    output = "✅ Command executed successfully (no output)"
            except subprocess.TimeoutExpired:
                output = "⏰ Command timeout (30 seconds)"
            except Exception as e:
                output = f"❌ Command error: {str(e)[:500]}"
        
        # Format response
        prompt = f"┌──({uid}@kali)-[{cwd}]\n└─$ {command}"
        response = f"{prompt}\n\n{output}"
        
        if len(response) > 4000:
            # Save to file
            temp_file = os.path.join(TEMP_DIR, f"kali_output_{uid}_{int(time.time())}.txt")
            with open(temp_file, 'w', encoding='utf-8') as f:
                f.write(response)
            
            with open(temp_file, 'rb') as f:
                bot.send_document(m.chat.id, f, caption=f"Command output: {command[:50]}")
        else:
            bot.reply_to(m, f"```\n{response}\n```", parse_mode='Markdown')
            
    except Exception as e:
        bot.reply_to(m, f"❌ Error: {str(e)[:500]}")

# ==========================================
# 🔧 HACKING TOOLS
# ==========================================
@bot.message_handler(func=lambda m: m.text == "🔧 Hacking Tools")
def hacking_tools_menu(m):
    uid = m.from_user.id
    is_spam, warning = check_spam(uid)
    if is_spam:
        return bot.send_message(m.chat.id, warning)
    
    mk = types.InlineKeyboardMarkup(row_width=2)
    
    mk.add(
        types.InlineKeyboardButton("🌐 IP Lookup", callback_data="tool_ip"),
        types.InlineKeyboardButton("🔌 Port Scan", callback_data="tool_port")
    )
    mk.add(
        types.InlineKeyboardButton("🔍 Admin Finder", callback_data="tool_admin"),
        types.InlineKeyboardButton("💉 SQLi Scan", callback_data="tool_sqli")
    )
    mk.add(
        types.InlineKeyboardButton("🦠 XSS Scan", callback_data="tool_xss"),
        types.InlineKeyboardButton("🔐 Hash ID", callback_data="tool_hash")
    )
    mk.add(
        types.InlineKeyboardButton("📧 Email Valid", callback_data="tool_email"),
        types.InlineKeyboardButton("📱 Phone Info", callback_data="tool_phone")
    )
    mk.add(
        types.InlineKeyboardButton("🔗 DNS Lookup", callback_data="tool_dns"),
        types.InlineKeyboardButton("🔒 SSL Check", callback_data="tool_ssl")
    )
    mk.add(
        types.InlineKeyboardButton("📦 Subdomain", callback_data="tool_subdomain"),
        types.InlineKeyboardButton("🔄 Reverse IP", callback_data="tool_reverse")
    )
    mk.add(
        types.InlineKeyboardButton("🔨 C to Binary", callback_data="tool_c2bin"),
        types.InlineKeyboardButton("📋 Gen Pips", callback_data="tool_pips")
    )
    mk.add(
        types.InlineKeyboardButton("🔗 Whois", callback_data="tool_whois"),
        types.InlineKeyboardButton("💳 BIN Check", callback_data="tool_bin")
    )
    
    bot.reply_to(m, "🔧 HACKING TOOLS SUITE\n\nSelect a tool:", reply_markup=mk)

@bot.callback_query_handler(func=lambda c: c.data.startswith("tool_"))
def tool_handler(c):
    tool = c.data.split("_")[1]
    uid = c.from_user.id
    
    if tool == "c2bin":
        action_sessions[uid] = "c2bin"
        bot.send_message(c.message.chat.id, "🔨 Send your C/C++ file to compile to binary:")
        return
    
    elif tool == "pips":
        action_sessions[uid] = "gen_pips"
        bot.send_message(c.message.chat.id, "📋 Send your Python file to generate requirements.txt:")
        return
    
    # Other tools...
    prompts = {
        "ip": "🌐 Enter IP address:",
        "port": "🔌 Enter host/IP for port scan:",
        "admin": "🔍 Enter website URL for admin panel finder:",
        "sqli": "💉 Enter URL with parameters for SQL injection test:",
        "xss": "🦠 Enter URL for XSS test:",
        "hash": "🔐 Enter hash to identify:",
        "email": "📧 Enter email address to validate:",
        "phone": "📱 Enter phone number (with country code):",
        "dns": "🔗 Enter domain for DNS lookup:",
        "ssl": "🔒 Enter domain for SSL check:",
        "subdomain": "📦 Enter domain for subdomain scan:",
        "reverse": "🔄 Enter IP for reverse IP lookup:",
        "whois": "🔗 Enter domain for WHOIS lookup:",
        "bin": "💳 Enter BIN (first 6 digits of card):"
    }
    
    if tool in prompts:
        action_sessions[uid] = f"tool_{tool}"
        bot.send_message(c.message.chat.id, prompts[tool])
    else:
        bot.answer_callback_query(c.id, "Tool not implemented yet")

@bot.message_handler(func=lambda m: action_sessions.get(m.from_user.id, "").startswith("tool_"))
def run_tool(m):
    action = action_sessions[m.from_user.id]
    target = m.text.strip()
    uid = m.from_user.id
    
    try:
        if action == "tool_ip":
            try:
                r = requests.get(f"http://ip-api.com/json/{target}", timeout=10).json()
                if r.get('status') == 'success':
                    msg = f"""
🌐 IP Information:
├ IP: {r.get('query', 'N/A')}
├ Country: {r.get('country', 'N/A')}
├ City: {r.get('city', 'N/A')}
├ Region: {r.get('regionName', 'N/A')}
├ ISP: {r.get('isp', 'N/A')}
├ Org: {r.get('org', 'N/A')}
├ AS: {r.get('as', 'N/A')}
├ Latitude: {r.get('lat', 'N/A')}
└ Longitude: {r.get('lon', 'N/A')}
"""
                else:
                    msg = "❌ IP lookup failed"
            except:
                msg = "❌ IP lookup service error"
            
            bot.reply_to(m, msg)
            
        elif action == "tool_port":
            bot.reply_to(m, "🔌 Scanning ports...")
            open_ports = []
            
            for port, service in list(PORTS_DB.items())[:50]:  # Scan top 50 ports
                try:
                    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    sock.settimeout(0.5)
                    result = sock.connect_ex((target, port))
                    sock.close()
                    
                    if result == 0:
                        open_ports.append(f"🟢 {port} - {service}")
                except:
                    continue
            
            if open_ports:
                msg = f"🔌 Open ports on {target}:\n" + "\n".join(open_ports[:20])
                if len(open_ports) > 20:
                    msg += f"\n... and {len(open_ports) - 20} more ports"
            else:
                msg = f"🔴 No open ports found on {target}"
            
            bot.reply_to(m, msg)
            
        elif action == "tool_admin":
            if not target.startswith(('http://', 'https://')):
                target = 'http://' + target
            
            bot.reply_to(m, "🔍 Scanning for admin panels...")
            found = []
            
            for path in ADMIN_PATHS[:20]:
                try:
                    url = target.rstrip('/') + '/' + path.lstrip('/')
                    r = requests.get(url, timeout=3, headers={'User-Agent': random.choice(USER_AGENTS)})
                    
                    if r.status_code in [200, 301, 302, 403, 401]:
                        found.append(f"{url} ({r.status_code})")
                except:
                    continue
            
            if found:
                msg = f"✅ Found admin panels:\n" + "\n".join(found[:10])
                if len(found) > 10:
                    msg += f"\n... and {len(found) - 10} more"
            else:
                msg = "❌ No admin panels found"
            
            bot.reply_to(m, msg)
            
        # Add other tools implementations...
        
    except Exception as e:
        bot.reply_to(m, f"❌ Error: {str(e)[:200]}")
    finally:
        if uid in action_sessions:
            del action_sessions[uid]

# ==========================================
# 👑 ADMIN PANEL
# ==========================================
@bot.message_handler(func=lambda m: m.text == "👑 Admin Panel" and m.from_user.id == ADMIN_ID)
def admin_panel(m):
    mk = types.InlineKeyboardMarkup(row_width=2)
    
    mk.add(
        types.InlineKeyboardButton("📊 Stats", callback_data="admin_stats"),
        types.InlineKeyboardButton("👥 Users", callback_data="admin_users")
    )
    mk.add(
        types.InlineKeyboardButton("💬 Chat", callback_data="admin_chat"),
        types.InlineKeyboardButton("📢 Broadcast", callback_data="admin_broadcast")
    )
    mk.add(
        types.InlineKeyboardButton("🚫 Ban User", callback_data="admin_ban"),
        types.InlineKeyboardButton("✅ Unban User", callback_data="admin_unban")
    )
    mk.add(
        types.InlineKeyboardButton("🔑 Gen Keys", callback_data="admin_genkeys"),
        types.InlineKeyboardButton("📁 All Files", callback_data="admin_allfiles")
    )
    mk.add(
        types.InlineKeyboardButton("⚙️ Settings", callback_data="admin_settings"),
        types.InlineKeyboardButton("🧹 Cleanup", callback_data="admin_cleanup")
    )
    mk.add(
        types.InlineKeyboardButton("📋 Logs", callback_data="admin_logs"),
        types.InlineKeyboardButton("🔒 Security", callback_data="admin_security")
    )
    
    bot.reply_to(m, "👑 ADMIN CONTROL PANEL\n\nSelect an option:", reply_markup=mk)

@bot.callback_query_handler(func=lambda c: c.data == "admin_stats" and c.from_user.id == ADMIN_ID)
def admin_stats(c):
    conn = sqlite3.connect(DB_PATH)
    
    # Get stats
    total_users = conn.execute('SELECT COUNT(*) FROM users').fetchone()[0]
    active_24h = conn.execute('SELECT COUNT(*) FROM users WHERE last_active > datetime("now", "-1 day")').fetchone()[0]
    premium_users = conn.execute('SELECT COUNT(*) FROM subs WHERE expiry > datetime("now")').fetchone()[0]
    total_files = conn.execute('SELECT COUNT(*) FROM files').fetchone()[0]
    running_files = conn.execute('SELECT COUNT(*) FROM files WHERE status="running"').fetchone()[0]
    banned_users = conn.execute('SELECT COUNT(*) FROM users WHERE is_banned=1').fetchone()[0]
    
    # Disk usage
    total_size = 0
    for dirpath, dirnames, filenames in os.walk(UPLOAD_DIR):
        for f in filenames:
            fp = os.path.join(dirpath, f)
            if os.path.exists(fp):
                total_size += os.path.getsize(fp)
    
    conn.close()
    
    # System info
    sys_info = f"""
📊 BOT STATISTICS
────────────────
👥 Total Users: {total_users}
🟢 Active (24h): {active_24h}
👑 Premium Users: {premium_users}
📁 Total Files: {total_files}
🚀 Running Files: {running_files}
🚫 Banned Users: {banned_users}
💾 Storage Used: {total_size / (1024*1024):.2f} MB

⚡ System Info:
├ Python: {sys.version.split()[0]}
├ Platform: {platform.system()} {platform.release()}
├ CPU Cores: {psutil.cpu_count()}
├ CPU Usage: {psutil.cpu_percent()}%
├ Memory: {psutil.virtual_memory().percent}%
└ Disk: {psutil.disk_usage('/').percent}%
"""
    
    bot.send_message(c.message.chat.id, sys_info)

@bot.callback_query_handler(func=lambda c: c.data == "admin_users" and c.from_user.id == ADMIN_ID)
def admin_users(c):
    conn = sqlite3.connect(DB_PATH)
    users = conn.execute('''
        SELECT user_id, username, first_name, join_date, last_active, is_banned 
        FROM users 
        ORDER BY last_active DESC 
        LIMIT 100
    ''').fetchall()
    conn.close()
    
    if not users:
        bot.answer_callback_query(c.id, "No users found!")
        return
    
    # Create user list file
    user_list = "👥 USER LIST\n\n"
    for user in users:
        uid, username, first_name, join_date, last_active, is_banned = user
        status = "🚫" if is_banned else "✅"
        user_list += f"{status} {uid}: {first_name} (@{username})\n"
        user_list += f"   Joined: {join_date[:10]} | Active: {last_active[:10]}\n\n"
    
    # Send as file if too long
    if len(user_list) > 4000:
        with open("user_list.txt", "w", encoding='utf-8') as f:
            f.write(user_list)
        
        with open("user_list.txt", "rb") as f:
            bot.send_document(c.message.chat.id, f, caption="User List (100 most recent)")
    else:
        bot.send_message(c.message.chat.id, user_list)

@bot.callback_query_handler(func=lambda c: c.data == "admin_chat" and c.from_user.id == ADMIN_ID)
def admin_chat(c):
    conn = sqlite3.connect(DB_PATH)
    
    # Get recent chats
    recent_chats = conn.execute('''
        SELECT DISTINCT user_id FROM messages 
        WHERE timestamp > datetime("now", "-7 days")
        ORDER BY timestamp DESC
        LIMIT 20
    ''').fetchall()
    
    conn.close()
    
    if not recent_chats:
        bot.send_message(c.message.chat.id, "💬 No recent chats found.")
        return
    
    mk = types.InlineKeyboardMarkup(row_width=2)
    for user_id in recent_chats:
        user_info = get_user_info(user_id[0])
        mk.add(types.InlineKeyboardButton(user_info[:30], callback_data=f"chatwith_{user_id[0]}"))
    
    mk.add(types.InlineKeyboardButton("🔙 Back", callback_data="back_admin"))
    
    bot.edit_message_text("💬 Select user to chat with:", c.message.chat.id, c.message.message_id, reply_markup=mk)

@bot.callback_query_handler(func=lambda c: c.data.startswith("chatwith_") and c.from_user.id == ADMIN_ID)
def start_chat_with_user(c):
    user_id = int(c.data.split("_")[1])
    admin_chat_sessions[c.from_user.id] = user_id
    
    user_info = get_user_info(user_id)
    
    bot.send_message(
        c.message.chat.id,
        f"💬 Chatting with:\n{user_info}\n\nType your message below:\n(Type /exit to end chat)"
    )

@bot.message_handler(func=lambda m: m.from_user.id == ADMIN_ID and m.from_user.id in admin_chat_sessions)
def send_admin_message(m):
    if m.text == '/exit':
        if m.from_user.id in admin_chat_sessions:
            del admin_chat_sessions[m.from_user.id]
        bot.send_message(m.chat.id, "👋 Chat ended.")
        return
    
    user_id = admin_chat_sessions[m.from_user.id]
    
    try:
        # Send to user
        bot.send_message(user_id, f"📨 Message from Admin:\n\n{m.text}")
        
        # Save message
        with DB_LOCK:
            conn = sqlite3.connect(DB_PATH)
            conn.execute('INSERT INTO messages (user_id, message, is_from_admin) VALUES (?, ?, ?)', 
                        (user_id, m.text, 1))
            conn.commit()
            conn.close()
        
        # Confirm to admin
        bot.reply_to(m, f"✅ Message sent to user {user_id}")
        
    except Exception as e:
        bot.reply_to(m, f"❌ Failed to send: {str(e)}")

@bot.callback_query_handler(func=lambda c: c.data == "admin_ban" and c.from_user.id == ADMIN_ID)
def admin_ban(c):
    action_sessions[c.from_user.id] = "ban_user"
    bot.send_message(c.message.chat.id, "🚫 Enter user ID to ban:\n\nFormat: user_id [reason]\nExample: 123456789 Spamming")

@bot.message_handler(func=lambda m: action_sessions.get(m.from_user.id) == "ban_user" and m.from_user.id == ADMIN_ID)
def ban_user_process(m):
    try:
        parts = m.text.strip().split(' ', 1)
        user_id = int(parts[0])
        reason = parts[1] if len(parts) > 1 else "Admin ban"
        
        # Ban in database
        with DB_LOCK:
            conn = sqlite3.connect(DB_PATH)
            conn.execute('UPDATE users SET is_banned=1, ban_reason=?, ban_until=datetime("now", "+30 days") WHERE user_id=?', 
                        (reason, user_id))
            
            # Add to ban history
            conn.execute('INSERT INTO bans (user_id, admin_id, reason, duration_minutes) VALUES (?, ?, ?, ?)',
                        (user_id, m.from_user.id, reason, 43200))  # 30 days
            
            conn.commit()
            conn.close()
        
        # Add to banned users cache
        banned_users[user_id] = time.time() + (30 * 24 * 3600)
        
        user_info = get_user_info(user_id)
        bot.reply_to(m, f"✅ User banned:\n{user_info}\nReason: {reason}")
        
        log_to_group(f"🚫 USER BANNED\n👤 {user_info}\n👑 By: {m.from_user.id}\n📝 Reason: {reason}", user_id=user_id)
        
    except ValueError:
        bot.reply_to(m, "❌ Invalid user ID format!")
    except Exception as e:
        bot.reply_to(m, f"❌ Error: {str(e)}")
    finally:
        if m.from_user.id in action_sessions:
            del action_sessions[m.from_user.id]

# ==========================================
# 💬 CHAT SUPPORT FOR USERS
# ==========================================
@bot.message_handler(func=lambda m: m.text == "💬 Chat Support")
def chat_support(m):
    uid = m.from_user.id
    is_spam, warning = check_spam(uid)
    if is_spam:
        return bot.send_message(m.chat.id, warning)
    
    txt = """
💬 CHAT SUPPORT
──────────────
You can message me directly and I'll forward it to the admin.

The admin will respond when available.

⚠️ Rules:
• No spamming (max 5 messages per minute)
• Be respectful
• No illegal requests

Type your message below:
"""
    bot.reply_to(m, txt)

@bot.message_handler(func=lambda m: not m.text.startswith('/') and m.chat.type == 'private' and m.from_user.id != ADMIN_ID)
def handle_user_message(m):
    """Forward user messages to admin"""
    uid = m.from_user.id
    
    # Check spam
    is_spam, warning = check_spam(uid)
    if is_spam:
        return bot.send_message(m.chat.id, warning)
    
    # Save message
    with DB_LOCK:
        conn = sqlite3.connect(DB_PATH)
        conn.execute('INSERT INTO messages (user_id, message, is_from_admin) VALUES (?, ?, ?)', 
                    (uid, m.text, 0))
        conn.commit()
        conn.close()
    
    # Save to chat file
    chat_file = os.path.join(CHAT_DIR, f"{uid}.txt")
    with open(chat_file, 'a', encoding='utf-8') as f:
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        f.write(f"[{timestamp}] User: {m.text}\n")
    
    # Forward to admin
    try:
        user_info = get_user_info(uid)
        admin_msg = f"""
📩 NEW MESSAGE
─────────────
👤 From: {user_info}
🆔 ID: {uid}
⏰ Time: {datetime.now().strftime('%H:%M:%S')}

💬 {m.text}
"""
        bot.send_message(ADMIN_ID, admin_msg)
        
        # Confirm to user
        bot.reply_to(m, "✅ Message sent to admin. You'll get a response soon.")
        
    except Exception as e:
        print(f"Chat forwarding error: {e}")

# ==========================================
# 🚀 START BOT
# ==========================================
def cleanup_processes():
    """Cleanup all running processes"""
    for uid in list(user_processes.keys()):
        for fname, proc in user_processes[uid].items():
            try:
                proc.terminate()
            except:
                pass
        user_processes[uid] = {}

def get_bot_info():
    """Get bot startup info"""
    info = f"""
╔══════════════════════════════════════════╗
║         🚀 ULTIMATE BOT V3.0             ║
║         👑 Admin: {ADMIN_ID}             ║
║         ⚡ Started: {datetime.now()}     ║
║         📁 Files: {len(os.listdir(UPLOAD_DIR))} users     ║
╚══════════════════════════════════════════╝
"""
    return info

# Register cleanup on exit
import atexit
atexit.register(cleanup_processes)

if __name__ == "__main__":
    print(get_bot_info())
    print("⚡ Starting bot...")
    
    try:
        bot.infinity_polling(timeout=60, long_polling_timeout=60)
    except Exception as e:
        print(f"❌ Bot crashed: {e}")
        print(f"🔧 Traceback: {traceback.format_exc()}")
        time.sleep(5)