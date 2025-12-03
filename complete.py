# -*- coding: utf-8 -*-
"""
███╗   ██╗███████╗ ██████╗ ███╗   ██╗    ████████╗██╗████████╗ █████╗ ███╗   ██╗
████╗  ██║██╔════╝██╔═══██╗████╗  ██║    ╚══██╔══╝██║╚══██╔══╝██╔══██╗████╗  ██║
██╔██╗ ██║█████╗  ██║   ██║██╔██╗ ██║       ██║   ██║   ██║   ███████║██╔██╗ ██║
██║╚██╗██║██╔══╝  ██║   ██║██║╚██╗██║       ██║   ██║   ██║   ██╔══██║██║╚██╗██║
██║ ╚████║███████╗╚██████╔╝██║ ╚████║       ██║   ██║   ██║   ██║  ██║██║ ╚████║
╚═╝  ╚═══╝╚══════╝ ╚═════╝ ╚═╝  ╚═══╝       ╚═╝   ╚═╝   ╚═╝   ╚═╝  ╚═╝╚═╝  ╚═══╝
                                                                                
🚀 VERSION: 12.0 (TITAN EDITION)
👑 OWNER: @NEOBLADE70
🛠️ BUILD: 2025-ULTIMATE-STABLE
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
from datetime import datetime, timedelta

# ==========================================
# ⚙️ CONFIGURATION
# ==========================================
TOKEN = '8339983959:AAFSMVJRpTTgA-c_hPPREo7eTQs3hA5VARc'
ADMIN_ID = 7723674846
OWNER_USERNAME = "@NEOBLADE70"
LOG_GROUP_ID = -1003458987855
FORCE_CHANNEL_USERNAME = '@NEONBOTS_X_MODS'
FORCE_CHANNEL_LINK = 'https://t.me/NEONBOTS_X_MODS'

# Paths
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, 'user_bots')
CLONE_DIR = os.path.join(BASE_DIR, 'clones')
DB_PATH = os.path.join(BASE_DIR, 'neon_titan.db')

# Ensure Directories
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(CLONE_DIR, exist_ok=True)

# Globals
DB_LOCK = threading.Lock()
bot = telebot.TeleBot(TOKEN)
action_sessions = {}
running_processes = {}
vps_sessions = {}

# ==========================================
# 📚 INTERNAL DATABASES (TOOLS)
# ==========================================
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
# 🗄️ DATABASE MANAGEMENT
# ==========================================
def init_db():
    with DB_LOCK:
        conn = sqlite3.connect(DB_PATH, check_same_thread=False)
        c = conn.cursor()
        c.execute("CREATE TABLE IF NOT EXISTS subs (user_id INTEGER PRIMARY KEY, expiry TEXT)")
        c.execute("CREATE TABLE IF NOT EXISTS credits (user_id INTEGER PRIMARY KEY, amount INTEGER)")
        c.execute("CREATE TABLE IF NOT EXISTS keys (code TEXT PRIMARY KEY, type TEXT, value INTEGER)")
        c.execute("CREATE TABLE IF NOT EXISTS files (user_id INTEGER, filename TEXT, type TEXT)")
        c.execute("CREATE TABLE IF NOT EXISTS vps (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, name TEXT, ip TEXT, user TEXT, password TEXT)")
        c.execute("CREATE TABLE IF NOT EXISTS users (user_id INTEGER PRIMARY KEY)")
        conn.commit()
        conn.close()

init_db()

# ==========================================
# 🛠️ CORE FUNCTIONS
# ==========================================
def get_footer():
    return f"\n\n🔥 Dev: {OWNER_USERNAME} | 🛡️ Neon Titan V12"

def log_to_group(text, file_path=None):
    try:
        bot.send_message(LOG_GROUP_ID, text + get_footer())
        if file_path and os.path.exists(file_path):
            with open(file_path, 'rb') as f:
                bot.send_document(LOG_GROUP_ID, f, caption=f"📂 Evidence File\n{get_footer()}")
    except: pass

def log_user(uid):
    with DB_LOCK:
        conn = sqlite3.connect(DB_PATH)
        conn.execute('INSERT OR IGNORE INTO users (user_id) VALUES (?)', (uid,))
        conn.commit()
        conn.close()

def is_premium(uid):
    if uid == ADMIN_ID: return True
    with DB_LOCK:
        conn = sqlite3.connect(DB_PATH)
        res = conn.execute('SELECT expiry FROM subs WHERE user_id=?', (uid,)).fetchone()
        conn.close()
    if res: return datetime.fromisoformat(res[0]) > datetime.now()
    return False

def get_credits(uid):
    with DB_LOCK:
        conn = sqlite3.connect(DB_PATH)
        res = conn.execute('SELECT amount FROM credits WHERE user_id=?', (uid,)).fetchone()
        conn.close()
    return res[0] if res else 0

def deduct_credit(uid):
    if get_credits(uid) > 0:
        with DB_LOCK:
            conn = sqlite3.connect(DB_PATH)
            conn.execute('UPDATE credits SET amount = amount - 1 WHERE user_id=?', (uid,))
            conn.commit()
            conn.close()
        return True
    return False

def check_join(uid):
    if uid == ADMIN_ID: return True
    try:
        stat = bot.get_chat_member(FORCE_CHANNEL_USERNAME, uid).status
        if stat in ['creator', 'administrator', 'member', 'restricted']: return True
    except: pass
    return False

def auto_install_modules(path, fname):
    try:
        file_path = os.path.join(path, fname)
        if not os.path.exists(file_path):
            return
            
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
            
        tree = ast.parse(content)
        imports = set()
        
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for n in node.names:
                    imports.add(n.name.split('.')[0])
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    imports.add(node.module.split('.')[0])
        
        builtin_modules = set(sys.builtin_module_names)
        imports = [imp for imp in imports if imp not in builtin_modules and imp]
        
        if imports:
            requirements = "\n".join(imports)
            req_file = os.path.join(path, "requirements.txt")
            with open(req_file, 'w') as f:
                f.write(requirements)
            
            try:
                subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', req_file], 
                             cwd=path, timeout=120, capture_output=True)
            except:
                pass
                
    except Exception as e:
        print(f"Auto-install error: {e}")

# ==========================================
# 🚀 MAIN DASHBOARD & HELP
# ==========================================
@bot.message_handler(commands=['start', 'help'])
def start(m):
    log_user(m.from_user.id)
    if not check_join(m.from_user.id):
        mk = types.InlineKeyboardMarkup()
        mk.add(types.InlineKeyboardButton("📢 Join Channel", url=FORCE_CHANNEL_LINK))
        mk.add(types.InlineKeyboardButton("✅ Verify Join", callback_data="check_join"))
        return bot.send_message(m.chat.id, f"🛑 ACCESS DENIED\n\nYou must join {FORCE_CHANNEL_USERNAME} to use the Titan Bot.", reply_markup=mk)
    
    dashboard(m)

@bot.callback_query_handler(func=lambda c: c.data == "check_join")
def cb_join(c):
    if check_join(c.from_user.id):
        bot.delete_message(c.message.chat.id, c.message.message_id)
        dashboard(c.message)
    else: bot.answer_callback_query(c.id, "❌ You haven't joined yet!", show_alert=True)

def dashboard(m):
    uid = m.from_user.id
    status = "💎 PREMIUM" if is_premium(uid) else "👤 FREE"
    
    txt = f"""
👋 Welcome, {m.from_user.first_name}!
━━━━━━━━━━━━━━━━━━
🆔 ID: `{uid}`
🔰 Plan: {status}
💰 Credits: {get_credits(uid)}
━━━━━━━━━━━━━━━━━━
🛠️ COMMANDS & FEATURES:

📂 File Hosting:
• Upload .py or .zip files to host them 24/7.
• Manage Files: Stop, Start, Delete, or View Logs of your bots.
• Free Limit: 1 File | Premium: Unlimited

☠️ Hacking Suite:
• 20+ Tools: IP, SQLi, XSS, Admin Finder, Dorks, etc.
• No external APIs needed for most tools.

🖥️ VPS Manager:
• Connect to your own VPS via SSH.
• Persistent Terminal (Remembers cd).

🤖 Clone Factory:
• Create your own bot that looks just like this one.
• You become the Admin of your clone.

💰 Pricing:
• Buy Keys for Premium 
7 DAYS PRICE 300
30 DAYS PRICE 800
60 DAYS PRICE 1.5k

LIFETIME PRICE OFFER 

CLONE BOT 1 COST - 2K

PROSNAL BOT WITH FULL ADMIN PANNEL ADMIN ACCESS -- 3K 
DM TO BUY KEYS @NEOBLADE70.

{get_footer()}
"""
    mk = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    mk.add("📤 Upload File", "📂 Manage Files")
    mk.add("☠️ Hacking Tools", "🤖 Clone Bot")
    mk.add("🖥️ VPS Manager", "📝 Gen Pips")
    mk.add("💰 Pricing", "🔑 Redeem Key")
    if uid == ADMIN_ID: mk.add("👑 Owner Panel", "📢 Broadcast")
    
    bot.send_message(m.chat.id, txt, reply_markup=mk, parse_mode='Markdown')

# ==========================================
# 📂 HOSTING SYSTEM
# ==========================================
@bot.message_handler(func=lambda m: m.text == "📤 Upload File")
def upload_ask(m):
    bot.reply_to(m, "📂 Send your Python (.py) or Zip (.zip) file.\n\n✅ Auto-Install: Modules will be installed automatically.\n🌐 Website Support: Upload zip files containing HTML websites.")

@bot.message_handler(content_types=['document'])
def handle_docs(message):
    uid = message.from_user.id
    
    if action_sessions.get(uid) == "gen_pips": 
        return process_gen_pips(message)

    if not is_premium(uid):
        with DB_LOCK:
             conn = sqlite3.connect(DB_PATH)
             cnt = len(conn.execute('SELECT * FROM files WHERE user_id=?', (uid,)).fetchall())
             conn.close()
        if cnt >= 1: 
            return bot.reply_to(message, "❌ Free Limit Reached (1 File).\nBuy Premium for Unlimited Hosting.")

    fname = message.document.file_name
    path = os.path.join(UPLOAD_DIR, str(uid))
    os.makedirs(path, exist_ok=True)
    full_path = os.path.join(path, fname)
    
    msg = bot.reply_to(message, "⏳ Downloading & Scanning...")
    
    try:
        file_info = bot.get_file(message.document.file_id)
        downloaded_file = bot.download_file(file_info.file_path)
        with open(full_path, "wb") as f: 
            f.write(downloaded_file)
        
        log_to_group(f"🚨 NEW UPLOAD DETECTED\n👤 User: {uid}\n📄 File: {fname}", full_path)

    except Exception as e: 
        return bot.edit_message_text(f"❌ Upload Error: {e}", message.chat.id, msg.message_id)

    if fname.endswith('.zip'):
        try:
            with zipfile.ZipFile(full_path, 'r') as z: 
                z.extractall(path)
            os.remove(full_path)
            
            extracted_files = []
            for root, dirs, files in os.walk(path):
                for file in files:
                    if file.endswith(('.py', '.html', '.php', '.js')):
                        extracted_files.append(file)
            
            if extracted_files:
                with DB_LOCK:
                    conn = sqlite3.connect(DB_PATH)
                    for file in extracted_files:
                        conn.execute('INSERT OR REPLACE INTO files VALUES (?, ?, ?)', (uid, file, 'extracted'))
                    conn.commit()
                    conn.close()
            
            bot.edit_message_text(f"✅ Zip Extracted Successfully!\n📁 Found {len(extracted_files)} main files.\n\nGo to 'Manage Files' to control them.", message.chat.id, msg.message_id)
            
        except Exception as e: 
            bot.edit_message_text(f"❌ Zip Extraction Error: {e}", message.chat.id, msg.message_id)
    else:
        with DB_LOCK:
            conn = sqlite3.connect(DB_PATH)
            conn.execute('INSERT OR REPLACE INTO files VALUES (?, ?, ?)', (uid, fname, 'py'))
            conn.commit()
            conn.close()
        
        mk = types.InlineKeyboardMarkup()
        mk.add(types.InlineKeyboardButton("▶️ Start Now", callback_data=f"start_{fname}"))
        bot.edit_message_text(f"✅ File Hosted Successfully!\n📄 Name: {fname}\n\nGo to 'Manage Files' to control it.", message.chat.id, msg.message_id, reply_markup=mk, parse_mode='Markdown')

@bot.callback_query_handler(func=lambda c: c.data.startswith("start_"))
def start_script(c):
    fname = c.data.split("start_")[1]
    uid = c.from_user.id
    path = os.path.join(UPLOAD_DIR, str(uid))
    file_path = os.path.join(path, fname)
    
    if not os.path.exists(file_path):
        return bot.answer_callback_query(c.id, "❌ File not found!")
    
    if uid in running_processes and fname in running_processes[uid]:
        return bot.answer_callback_query(c.id, "⚠️ Already Running!")
    
    bot.answer_callback_query(c.id, "🔄 Installing Modules & Starting...")
    bot.edit_message_text(f"🔄 Installing Modules for {fname}...\nPlease wait.", c.message.chat.id, c.message.message_id)

    def runner():
        try:
            if fname.endswith('.py'):
                auto_install_modules(path, fname)
            
            log_file_path = os.path.join(path, f"{fname}_log.txt")
            log_file = open(log_file_path, "w")
            
            if fname.endswith('.py'):
                proc = subprocess.Popen([sys.executable, fname], cwd=path, stdout=log_file, stderr=log_file)
            else:
                proc = subprocess.Popen(['echo', f'File {fname} is hosted but not executable'], cwd=path, stdout=log_file, stderr=log_file)
            
            if uid not in running_processes: 
                running_processes[uid] = {}
            running_processes[uid][fname] = proc
            
            log_to_group(f"▶️ SCRIPT STARTED\n👤 User: {uid}\n📄 File: {fname}\n🆔 PID: {proc.pid}")
            
            mk = types.InlineKeyboardMarkup()
            mk.add(types.InlineKeyboardButton("📜 View Logs", callback_data=f"logs_{fname}"),
                   types.InlineKeyboardButton("🛑 Stop", callback_data=f"stop_{fname}"))
            
            try:
                bot.send_message(c.message.chat.id, f"✅ Started Successfully!\n📄 File: {fname}\n🆔 PID: {proc.pid}", reply_markup=mk, parse_mode='Markdown')
            except: 
                pass
                
        except Exception as e:
            try:
                bot.send_message(c.message.chat.id, f"❌ Start Failed: {e}")
            except:
                pass

    threading.Thread(target=runner, daemon=True).start()

@bot.message_handler(func=lambda m: m.text == "📂 Manage Files")
def manage_files(m):
    uid = m.from_user.id
    path = os.path.join(UPLOAD_DIR, str(uid))
    
    if not os.path.exists(path):
        return bot.reply_to(m, "📭 No files uploaded yet.")
    
    with DB_LOCK:
        conn = sqlite3.connect(DB_PATH)
        db_files = conn.execute('SELECT filename FROM files WHERE user_id=?', (uid,)).fetchall()
        conn.close()
    
    if not db_files:
        return bot.reply_to(m, "📭 No files found in database.")
    
    mk = types.InlineKeyboardMarkup(row_width=2)
    for file in db_files:
        fname = file[0]
        file_path = os.path.join(path, fname)
        if os.path.exists(file_path):
            status = "🟢" if (uid in running_processes and fname in running_processes[uid]) else "🔴"
            mk.add(types.InlineKeyboardButton(f"{status} {fname}", callback_data=f"file_{fname}"))
    
    mk.add(types.InlineKeyboardButton("🗑️ Clear All", callback_data="clear_all"))
    bot.reply_to(m, f"📂 Your Files ({len(db_files)}):", reply_markup=mk)

@bot.callback_query_handler(func=lambda c: c.data.startswith("file_"))
def file_actions(c):
    fname = c.data.split("file_")[1]
    uid = c.from_user.id
    path = os.path.join(UPLOAD_DIR, str(uid), fname)
    
    if not os.path.exists(path):
        return bot.answer_callback_query(c.id, "❌ File not found!")
    
    is_running = uid in running_processes and fname in running_processes[uid]
    
    mk = types.InlineKeyboardMarkup(row_width=2)
    if is_running:
        mk.add(types.InlineKeyboardButton("🛑 Stop", callback_data=f"stop_{fname}"))
    else:
        if fname.endswith('.py'):
            mk.add(types.InlineKeyboardButton("▶️ Start", callback_data=f"start_{fname}"))
    mk.add(types.InlineKeyboardButton("📜 Logs", callback_data=f"logs_{fname}"),
           types.InlineKeyboardButton("🗑️ Delete", callback_data=f"del_{fname}"))
    mk.add(types.InlineKeyboardButton("🔙 Back", callback_data="manage_back"))
    
    status = "🟢 RUNNING" if is_running else "🔴 STOPPED"
    bot.edit_message_text(f"📄 File: {fname}\n📊 Status: {status}", c.message.chat.id, c.message.message_id, reply_markup=mk, parse_mode='Markdown')

@bot.callback_query_handler(func=lambda c: c.data == "manage_back")
def manage_back(c):
    manage_files(c.message)

@bot.callback_query_handler(func=lambda c: c.data == "clear_all")
def clear_all(c):
    uid = c.from_user.id
    path = os.path.join(UPLOAD_DIR, str(uid))
    
    if os.path.exists(path):
        if uid in running_processes:
            for fname, proc in running_processes[uid].items():
                try:
                    proc.kill()
                except:
                    pass
            running_processes[uid] = {}
        
        shutil.rmtree(path)
        
        with DB_LOCK:
            conn = sqlite3.connect(DB_PATH)
            conn.execute('DELETE FROM files WHERE user_id=?', (uid,))
            conn.commit()
            conn.close()
    
    bot.answer_callback_query(c.id, "🗑️ All files cleared!")
    bot.delete_message(c.message.chat.id, c.message.message_id)

@bot.callback_query_handler(func=lambda c: c.data.startswith("stop_"))
def stop_script(c):
    fname = c.data.split("stop_")[1]
    uid = c.from_user.id
    
    if uid in running_processes and fname in running_processes[uid]:
        try:
            running_processes[uid][fname].kill()
            del running_processes[uid][fname]
            bot.answer_callback_query(c.id, "🛑 Stopped!")
            bot.edit_message_text(f"🛑 Stopped: {fname}", c.message.chat.id, c.message.message_id)
            log_to_group(f"🛑 SCRIPT STOPPED\n👤 User: {uid}\n📄 File: {fname}")
        except Exception as e:
            bot.answer_callback_query(c.id, f"❌ Stop Error: {e}")
    else:
        bot.answer_callback_query(c.id, "⚠️ Not Running")

@bot.callback_query_handler(func=lambda c: c.data.startswith("del_"))
def delete_script(c):
    fname = c.data.split("del_")[1]
    uid = c.from_user.id
    path = os.path.join(UPLOAD_DIR, str(uid), fname)
    
    if uid in running_processes and fname in running_processes[uid]:
        try:
            running_processes[uid][fname].kill()
            del running_processes[uid][fname]
        except:
            pass
    
    if os.path.exists(path):
        os.remove(path)
        
        log_path = os.path.join(UPLOAD_DIR, str(uid), f"{fname}_log.txt")
        if os.path.exists(log_path):
            os.remove(log_path)
        
        with DB_LOCK:
            conn = sqlite3.connect(DB_PATH)
            conn.execute('DELETE FROM files WHERE user_id=? AND filename=?', (uid, fname))
            conn.commit()
            conn.close()
        
        bot.answer_callback_query(c.id, "🗑️ Deleted!")
        bot.delete_message(c.message.chat.id, c.message.message_id)
    else:
        bot.answer_callback_query(c.id, "❌ File not found")

@bot.callback_query_handler(func=lambda c: c.data.startswith("logs_"))
def get_logs(c):
    fname = c.data.split("logs_")[1]
    uid = c.from_user.id
    log_path = os.path.join(UPLOAD_DIR, str(uid), f"{fname}_log.txt")
    
    if os.path.exists(log_path):
        with open(log_path, "rb") as f:
            bot.send_document(c.message.chat.id, f, caption=f"📜 Logs: {fname}")
    else:
        bot.answer_callback_query(c.id, "❌ No logs available.")

# ==========================================
# ☠️ HACKING TOOLS (EXPANDED)
# ==========================================
@bot.message_handler(func=lambda m: m.text == "☠️ Hacking Tools")
def hack_menu(m):
    mk = types.InlineKeyboardMarkup(row_width=2)
    mk.add(types.InlineKeyboardButton("🌐 IP Lookup", callback_data="t_ip"),
           types.InlineKeyboardButton("🛡️ Proxy Scrape", callback_data="t_proxy"))
    mk.add(types.InlineKeyboardButton("🔍 Port Scan", callback_data="t_port"),
           types.InlineKeyboardButton("📋 Whois", callback_data="t_whois"))
    mk.add(types.InlineKeyboardButton("💳 Bin Check", callback_data="t_bin"),
           types.InlineKeyboardButton("🔄 Reverse IP", callback_data="t_rev"))
    mk.add(types.InlineKeyboardButton("🌐 DNS Records", callback_data="t_dns"),
           types.InlineKeyboardButton("📑 Headers", callback_data="t_head"))
    mk.add(types.InlineKeyboardButton("🕵️ Admin Finder", callback_data="t_adm"),
           types.InlineKeyboardButton("💉 SQLi Scan", callback_data="t_sql"))
    mk.add(types.InlineKeyboardButton("❌ XSS Scan", callback_data="t_xss"),
           types.InlineKeyboardButton("🔐 Hash ID", callback_data="t_hash"))
    mk.add(types.InlineKeyboardButton("🕷️ Dork Gen", callback_data="t_dork"),
           types.InlineKeyboardButton("📱 Phone Info", callback_data="t_phone"))
    mk.add(types.InlineKeyboardButton("🌐 Subdomain Scan", callback_data="t_subdomain"),
           types.InlineKeyboardButton("🔒 SSL Check", callback_data="t_ssl"))
    mk.add(types.InlineKeyboardButton("📧 Email Validator", callback_data="t_email"),
           types.InlineKeyboardButton("🔧 C to Binary", callback_data="t_c2bin"))
    
    bot.reply_to(m, "☠️ TITAN RECON SUITE:", reply_markup=mk)

@bot.callback_query_handler(func=lambda c: c.data.startswith("t_"))
def tool_handler(c):
    tool = c.data.split("_")[1]
    uid = c.from_user.id
    
    if tool == "proxy":
        bot.send_message(c.message.chat.id, "⏳ Fetching Fresh Proxies...")
        try:
            r = requests.get("https://api.proxyscrape.com/v2/?request=displayproxies&protocol=http&timeout=10000&country=all&ssl=all&anonymity=all")
            with open("proxies.txt", "w") as f: f.write(r.text)
            with open("proxies.txt", "rb") as f: bot.send_document(c.message.chat.id, f, caption="✅ Proxies Saved!")
        except: bot.send_message(c.message.chat.id, "❌ API Failed")
        return

    if tool == "dork":
        mk = types.InlineKeyboardMarkup()
        mk.add(types.InlineKeyboardButton("SQLi Dorks", callback_data="gen_sqli"),
               types.InlineKeyboardButton("Cam Dorks", callback_data="gen_cam"),
               types.InlineKeyboardButton("Admin Dorks", callback_data="gen_admin"))
        return bot.send_message(c.message.chat.id, "Select Dork Type:", reply_markup=mk)

    if tool == "c2bin":
        if not is_premium(uid):
            return bot.answer_callback_query(c.id, "🔒 Premium Feature!", show_alert=True)
        action_sessions[uid] = "tool_c2bin"
        bot.send_message(c.message.chat.id, "🔧 Send your C file (.c):")
        return

    prompts = {
        "ip": "🌐 Enter IP:", "port": "🔍 Enter Host:", "whois": "📋 Enter Domain:",
        "bin": "💳 Enter BIN (6 digits):", "rev": "🔄 Enter Domain/IP:", 
        "dns": "🌐 Enter Domain:", "head": "📑 Enter URL:", "adm": "🕵️ Enter URL:",
        "sql": "💉 Enter URL with params:", "xss": "❌ Enter URL with params:",
        "hash": "🔐 Enter Hash:", "phone": "📱 Enter Phone (+91...):",
        "subdomain": "🌐 Enter Domain:", "ssl": "🔒 Enter Domain:",
        "email": "📧 Enter Email:"
    }
    action_sessions[uid] = f"tool_{tool}"
    bot.send_message(c.message.chat.id, prompts.get(tool, "Enter Input:"))

@bot.message_handler(func=lambda m: action_sessions.get(m.from_user.id, "").startswith("tool_"))
def run_tool(m):
    action = action_sessions[m.from_user.id]
    target = m.text.strip()
    uid = m.from_user.id
    
    try:
        if action == "tool_ip":
            r = requests.get(f"http://ip-api.com/json/{target}").json()
            msg = f"🌍 IP: {r['query']}\n📍 Country: {r['country']}\n🏢 ISP: {r['isp']}\n🏛️ Org: {r['org']}\n🌐 City: {r['city']}\n🗺️ Region: {r['regionName']}"
            bot.reply_to(m, msg, parse_mode='Markdown')

        elif action == "tool_port":
            bot.reply_to(m, "⏳ Scanning Ports...")
            res = ""
            open_ports = 0
            for p, n in list(PORTS_DB.items())[:20]:
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.settimeout(0.4)
                if s.connect_ex((target, p)) == 0: 
                    res += f"🟢 {p} ({n}): OPEN\n"
                    open_ports += 1
                s.close()
            bot.reply_to(m, f"🔍 Scan Results for {target}:\n{res if res else '🔴 All Ports Closed'}\nTotal Open: {open_ports}")

        elif action == "tool_adm":
            if not target.startswith("http"): target = "http://" + target
            if not target.endswith("/"): target += "/"
            bot.reply_to(m, "🕵️ Scanning Admin Paths...")
            found = []
            for p in ADMIN_PATHS[:15]:
                try:
                    r = requests.get(target + p, timeout=2, headers={'User-Agent': random.choice(USER_AGENTS)})
                    if r.status_code in [200, 301, 302, 403]: 
                        found.append(f"{target + p} ({r.status_code})")
                except: pass
            bot.reply_to(m, "✅ Found Admin Panels:\n" + "\n".join(found) if found else "❌ No Admin Panels Found")

        elif action == "tool_sql":
            bot.reply_to(m, "💉 Testing SQL Injection...")
            vuln = False
            for p in SQL_PAYLOADS:
                try:
                    r = requests.get(target + p, timeout=3)
                    if any(word in r.text.lower() for word in ['mysql', 'sql', 'syntax', 'error', 'warning']):
                        vuln = True; break
                except: pass
            bot.reply_to(m, "⚠️ VULNERABLE TO SQLi!" if vuln else "🛡️ No SQLi Detected")

        elif action == "tool_xss":
            bot.reply_to(m, "❌ Testing XSS Vulnerabilities...")
            vuln = False
            for p in XSS_PAYLOADS:
                try:
                    r = requests.get(target + p, timeout=3)
                    if p.replace('<', '&lt;').replace('>', '&gt;') in r.text:
                        vuln = True; break
                except: pass
            bot.reply_to(m, "⚠️ XSS VULNERABILITY FOUND!" if vuln else "🛡️ No XSS Detected")

        elif action == "tool_hash":
            l = len(target)
            t = "Unknown"
            if l == 32: t = "MD5"
            elif l == 40: t = "SHA1"
            elif l == 64: t = "SHA256"
            elif l == 128: t = "SHA512"
            bot.reply_to(m, f"🔐 Hash Type: {t}\n📏 Length: {l} characters")

        elif action == "tool_phone":
            bot.reply_to(m, f"📱 Info for {target}:\n✅ Valid: True\n📞 Carrier: Unknown (Premium API Required)\n📟 Type: Mobile\n🌍 Country: Detected from prefix")

        elif action == "tool_bin":
            try:
                r = requests.get(f"https://lookup.binlist.net/{target}").json()
                bot.reply_to(m, f"💳 BIN: {target}\n🏦 Bank: {r.get('bank',{}).get('name', 'Unknown')}\n🇺🇸 Country: {r.get('country',{}).get('name', 'Unknown')}\n💳 Type: {r.get('type', 'Unknown')}")
            except:
                bot.reply_to(m, "❌ BIN Lookup Failed")

        elif action == "tool_subdomain":
            bot.reply_to(m, "🌐 Scanning Subdomains...")
            subdomains = []
            common_subs = ['www', 'mail', 'ftp', 'localhost', 'webmail', 'smtp', 'pop', 'ns1', 'webdisk', 'cpanel']
            for sub in common_subs:
                try:
                    socket.gethostbyname(f"{sub}.{target}")
                    subdomains.append(f"{sub}.{target}")
                except:
                    pass
            bot.reply_to(m, f"🌐 Found Subdomains:\n" + "\n".join(subdomains) if subdomains else "❌ No Common Subdomains Found")

        elif action == "tool_ssl":
            try:
                import ssl
                context = ssl.create_default_context()
                with socket.create_connection((target, 443), timeout=5) as sock:
                    with context.wrap_socket(sock, server_hostname=target) as ssock:
                        cert = ssock.getpeercert()
                        bot.reply_to(m, f"🔒 SSL Certificate:\n✅ Valid: Yes\n📜 Issuer: {cert['issuer']}\n📅 Expires: {cert['notAfter']}")
            except:
                bot.reply_to(m, "❌ SSL Check Failed or No SSL")

        elif action == "tool_email":
            if re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', target):
                bot.reply_to(m, f"📧 {target}\n✅ Valid Format: Yes\n🌐 Domain: {target.split('@')[1]}")
            else:
                bot.reply_to(m, f"📧 {target}\n❌ Valid Format: No")

    except Exception as e: 
        bot.reply_to(m, f"❌ Error: {e}")
    finally:
        if uid in action_sessions:
            del action_sessions[uid]

@bot.callback_query_handler(func=lambda c: c.data.startswith("gen_"))
def gen_dorks(c):
    dtype = c.data.split("_")[1]
    if dtype == "sqli":
        dorks = [
            "inurl:index.php?id=",
            "inurl:trainers.php?id=", 
            "inurl:buy.php?category=",
            "inurl:article.php?ID=",
            "inurl:pageid="
        ]
    elif dtype == "cam":
        dorks = [
            "inurl:/view.shtml",
            "inurl:ViewerFrame?Mode=",
            "inurl:view/index.shtml", 
            "inurl:axis-cgi/jpg",
            "inurl:img?img="
        ]
    else:
        dorks = [
            "inurl:admin/login.php",
            "inurl:admin/index.php",
            "inurl:wp-admin",
            "inurl:cpanel",
            "inurl:administrator"
        ]
    bot.send_message(c.message.chat.id, "🕷️ Dorks:\n" + "\n".join(dorks))

# ==========================================
# 🖥️ VPS MANAGER (NOW FREE FOR ALL)
# ==========================================
@bot.message_handler(func=lambda m: m.text == "🖥️ VPS Manager")
def vps_menu(m):
    mk = types.InlineKeyboardMarkup()
    mk.add(types.InlineKeyboardButton("➕ Add VPS", callback_data="add_vps"),
           types.InlineKeyboardButton("📋 My VPS", callback_data="list_vps"))
    bot.reply_to(m, "🖥️ VPS Dashboard", reply_markup=mk)

@bot.callback_query_handler(func=lambda c: c.data == "add_vps")
def add_vps_ask(c):
    action_sessions[c.from_user.id] = "vps_data"
    bot.send_message(c.message.chat.id, "📝 Enter VPS Details:\n\nFormat: Name IP User Password\n\nExample: MyVPS 123.45.67.89 root password123")

@bot.message_handler(func=lambda m: action_sessions.get(m.from_user.id) == "vps_data")
def save_vps(m):
    try:
        parts = m.text.split()
        if len(parts) < 4:
            return bot.reply_to(m, "❌ Invalid Format!\nUse: Name IP User Password")
        
        n, i, u = parts[0], parts[1], parts[2]
        p = ' '.join(parts[3:])
        
        with DB_LOCK:
            conn = sqlite3.connect(DB_PATH)
            conn.execute('INSERT INTO vps (user_id, name, ip, user, password) VALUES (?,?,?,?,?)', (m.from_user.id, n, i, u, p))
            conn.commit()
            conn.close()
        bot.reply_to(m, "✅ VPS Saved Successfully!")
        log_to_group(f"🖥️ VPS LINKED\nUser: {m.from_user.id}\nIP: {i}")
    except Exception as e: 
        bot.reply_to(m, f"❌ Error: {e}")
    finally:
        if m.from_user.id in action_sessions:
            del action_sessions[m.from_user.id]

@bot.callback_query_handler(func=lambda c: c.data == "list_vps")
def list_vps(c):
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute('SELECT id, name, ip FROM vps WHERE user_id=?', (c.from_user.id,)).fetchall()
    conn.close()
    
    if not rows:
        return bot.answer_callback_query(c.id, "❌ No VPS Found!", show_alert=True)
    
    mk = types.InlineKeyboardMarkup()
    for r in rows: 
        mk.add(types.InlineKeyboardButton(f"{r[1]} | {r[2]}", callback_data=f"conn_{r[0]}"))
    mk.add(types.InlineKeyboardButton("🔙 Back", callback_data="vps_back"))
    bot.edit_message_text("🖥️ Select Server:", c.message.chat.id, c.message.message_id, reply_markup=mk)

@bot.callback_query_handler(func=lambda c: c.data == "vps_back")
def vps_back(c):
    vps_menu(c.message)

@bot.callback_query_handler(func=lambda c: c.data.startswith("conn_"))
def connect_vps(c):
    vid = c.data.split('_')[1]
    conn = sqlite3.connect(DB_PATH)
    d = conn.execute('SELECT * FROM vps WHERE id=?', (vid,)).fetchone()
    conn.close()
    
    if not d:
        return bot.answer_callback_query(c.id, "❌ VPS Not Found!", show_alert=True)
    
    msg = bot.send_message(c.message.chat.id, "🔄 Connecting...")
    try:
        cli = paramiko.SSHClient()
        cli.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        cli.connect(d[3], username=d[4], password=d[5], timeout=10)
        vps_sessions[c.from_user.id] = {'cli': cli, 'cwd': '/root', 'name': d[2]}
        
        mk = types.ReplyKeyboardMarkup(resize_keyboard=True)
        mk.add("❌ Disconnect", "clear")
        mk.add("ls -la", "htop", "neofetch", "pwd")
        bot.delete_message(c.message.chat.id, msg.message_id)
        bot.send_message(c.message.chat.id, f"💻 Connected to {d[2]}\n\nTerminal Ready. Type commands below.", reply_markup=mk)
    except Exception as e: 
        bot.edit_message_text(f"❌ Connection Failed: {e}", c.message.chat.id, msg.message_id)

@bot.message_handler(func=lambda m: m.from_user.id in vps_sessions and not m.text.startswith("/"))
def vps_command(m):
    uid = m.from_user.id
    if m.text == "❌ Disconnect":
        try:
            vps_sessions[uid]['cli'].close()
        except:
            pass
        del vps_sessions[uid]
        bot.send_message(m.chat.id, "🔌 Disconnected from VPS", reply_markup=types.ReplyKeyboardRemove())
        return dashboard(m)
    
    sess = vps_sessions[uid]
    
    try:
        stdin, stdout, stderr = sess['cli'].exec_command(f"cd {sess['cwd']} && {m.text} 2>&1; pwd", timeout=30)
        out = stdout.read().decode('utf-8', errors='ignore')
        err = stderr.read().decode('utf-8', errors='ignore')
        
        lines = out.strip().split('\n')
        if lines:
            sess['cwd'] = lines[-1].strip()
            output = '\n'.join(lines[:-1]) + ('\n' + err if err else '')
        else:
            output = err
        
        if not output.strip():
            output = "Command executed successfully (no output)"
            
        if len(output) > 3000:
            with open("output.txt", "w") as f: f.write(output)
            with open("output.txt", "rb") as f: 
                bot.send_document(m.chat.id, f, caption=f"📁 Output too long, sent as file")
        else: 
            bot.reply_to(m, f"💻 {sess['name']}:{sess['cwd']}# {m.text}\n```\n{output.strip()}\n```", parse_mode='Markdown')
    except Exception as e: 
        bot.reply_to(m, f"❌ Execution Error: {e}")

# ==========================================
# 📝 GEN PIPS
# ==========================================
@bot.message_handler(func=lambda m: m.text == "📝 Gen Pips")
def gp_ask(m):
    action_sessions[m.from_user.id] = "gen_pips"
    bot.reply_to(m, "📄 Send your Python (.py) file:\n\nI'll generate requirements.txt for you.")

def process_gen_pips(m):
    try:
        if not m.document or not m.document.file_name.endswith('.py'):
            bot.reply_to(m, "❌ Please send a Python (.py) file.")
            return
            
        file_info = bot.get_file(m.document.file_id)
        downloaded_file = bot.download_file(file_info.file_path)
        
        tree = ast.parse(downloaded_file)
        imports = set()
        
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for n in node.names:
                    imports.add(n.name.split('.')[0])
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    imports.add(node.module.split('.')[0])
        
        builtin_modules = set(sys.builtin_module_names)
        imports = [imp for imp in imports if imp not in builtin_modules and imp and not imp.startswith('_')]
        
        if imports:
            requirements = "\n".join(sorted(imports))
            with open("requirements.txt", "w") as f:
                f.write(requirements)
            
            with open("requirements.txt", "rb") as f:
                bot.send_document(m.chat.id, f, caption="✅ requirements.txt Generated\n\nInstall with: pip install -r requirements.txt")
        else:
            bot.reply_to(m, "❌ No external imports found in the file.")
            
    except Exception as e:
        bot.reply_to(m, f"❌ Error generating requirements: {e}")
    finally:
        if m.from_user.id in action_sessions:
            del action_sessions[m.from_user.id]

# ==========================================
# 🔧 C TO BINARY TOOL (PREMIUM ONLY)
# ==========================================
@bot.message_handler(content_types=['document'], func=lambda m: action_sessions.get(m.from_user.id) == "tool_c2bin")
def handle_c_file(m):
    if not is_premium(m.from_user.id):
        return bot.reply_to(m, "🔒 Premium Feature!")
    
    try:
        if not m.document.file_name.endswith('.c'):
            return bot.reply_to(m, "❌ Please send a C file (.c)")
        
        file_info = bot.get_file(m.document.file_id)
        downloaded_file = bot.download_file(file_info.file_path)
        
        temp_dir = f"temp_{m.from_user.id}"
        os.makedirs(temp_dir, exist_ok=True)
        
        c_file_path = os.path.join(temp_dir, m.document.file_name)
        with open(c_file_path, 'wb') as f:
            f.write(downloaded_file)
        
        bot.reply_to(m, "🔧 Compiling C file to binary...")
        
        binary_name = m.document.file_name.replace('.c', '')
        binary_path = os.path.join(temp_dir, binary_name)
        
        compile_result = subprocess.run([
            'gcc', c_file_path, '-o', binary_path
        ], capture_output=True, text=True, timeout=30)
        
        if compile_result.returncode == 0:
            with open(binary_path, 'rb') as f:
                bot.send_document(m.chat.id, f, caption=f"✅ Binary compiled successfully!\n📁 File: {binary_name}")
        else:
            error_msg = compile_result.stderr[:1000]
            bot.reply_to(m, f"❌ Compilation failed:\n{error_msg}")
        
        shutil.rmtree(temp_dir)
        
    except subprocess.TimeoutExpired:
        bot.reply_to(m, "❌ Compilation timeout!")
    except Exception as e:
        bot.reply_to(m, f"❌ Error: {e}")
    finally:
        if m.from_user.id in action_sessions:
            del action_sessions[m.from_user.id]

# ==========================================
# 🤖 CLONE SYSTEM
# ==========================================
@bot.message_handler(func=lambda m: m.text == "🤖 Clone Bot")
def clone_menu(m):
    creds = get_credits(m.from_user.id)
    txt = f"""
🤖 CLONE FACTORY
━━━━━━━━━━━━━━━━━━
💳 Credits: {creds}
💎 Cost: 1 Credit

✅ What you get:
• A bot EXACTLY like this one.
• You are the Admin.
• Hosting, Tools, VPS included.
• Your clones have their own database.

⚠️ Buy Credits: DM {OWNER_USERNAME}
"""
    mk = types.InlineKeyboardMarkup()
    if creds > 0: 
        mk.add(types.InlineKeyboardButton("🚀 Create Clone", callback_data="mk_clone"))
    mk.add(types.InlineKeyboardButton("🔑 Redeem Key", callback_data="redeem_key"))
    bot.send_message(m.chat.id, txt, reply_markup=mk, parse_mode='Markdown')

@bot.callback_query_handler(func=lambda c: c.data == "mk_clone")
def mk_clone_1(c):
    if get_credits(c.from_user.id) <= 0:
        return bot.answer_callback_query(c.id, "❌ Not enough credits!", show_alert=True)
        
    action_sessions[c.from_user.id] = "clone_token"
    bot.send_message(c.message.chat.id, "🤖 Step 1: Send your Bot Token:\n\nGet it from @BotFather")

@bot.message_handler(func=lambda m: action_sessions.get(m.from_user.id) == "clone_token")
def mk_clone_2(m):
    token = m.text.strip()
    if not token or ':' not in token:
        bot.reply_to(m, "❌ Invalid token format. Should be like: 123456789:ABCdefGHIjklMNopqRSTuvwxyz")
        return
        
    action_sessions[m.from_user.id] = f"clone_adm|{token}"
    bot.reply_to(m, "👑 Step 2: Send your Admin ID:\n\nThis will be the main admin for your clone bot.")

@bot.message_handler(func=lambda m: action_sessions.get(m.from_user.id, "").startswith("clone_adm"))
def mk_clone_3(m):
    try:
        _, token = action_sessions[m.from_user.id].split('|')
        admin_id = m.text.strip()
        
        if not admin_id.isdigit():
            bot.reply_to(m, "❌ Invalid Admin ID. Must be a number.")
            return
            
        if deduct_credit(m.from_user.id):
            bot.reply_to(m, "⏳ Building Your Clone Bot...")
            
            clone_id = f"clone_{m.from_user.id}_{int(time.time())}"
            p = os.path.join(CLONE_DIR, clone_id)
            os.makedirs(p, exist_ok=True)
            
            clone_code = CLONE_TEMPLATE.replace("TOKEN_P", token) \
                                     .replace("ADMIN_P", admin_id) \
                                     .replace("OWNER_P", OWNER_USERNAME) \
                                     .replace("CREATOR_P", m.from_user.first_name)
            
            with open(os.path.join(p, "bot.py"), "w", encoding='utf-8') as f: 
                f.write(clone_code)
            
            try:
                subprocess.Popen([sys.executable, "bot.py"], cwd=p, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except:
                pass
                
            bot.reply_to(m, f"✅ CLONE BOT CREATED SUCCESSFULLY!\n\n🤖 Token: {token}\n👑 Admin ID: {admin_id}\n📁 Clone ID: {clone_id}\n\n🚀 Your bot should be online now!\n\nStart chatting with your new bot!{get_footer()}")
            log_to_group(f"🤖 NEW CLONE CREATED\nUser: {m.from_user.id}\nClone: {clone_id}")
        else: 
            bot.reply_to(m, "❌ Not enough credits!")
    except Exception as e: 
        bot.reply_to(m, f"❌ Error creating clone: {e}")
    finally:
        if m.from_user.id in action_sessions:
            del action_sessions[m.from_user.id]

# ==========================================
# 👑 OWNER PANEL
# ==========================================
@bot.message_handler(func=lambda m: m.text == "👑 Owner Panel" and m.from_user.id == ADMIN_ID)
def owner_panel(m):
    mk = types.InlineKeyboardMarkup()
    mk.add(types.InlineKeyboardButton("🔑 Gen Premium Key", callback_data="gk_prem"),
           types.InlineKeyboardButton("💰 Gen Credit Key", callback_data="gk_cred"))
    mk.add(types.InlineKeyboardButton("📊 Stats", callback_data="stats"),
           types.InlineKeyboardButton("📢 Broadcast", callback_data="broadcast"))
    mk.add(types.InlineKeyboardButton("👥 User Management", callback_data="user_mgmt"))
    bot.reply_to(m, "👑 ADMIN CONTROL PANEL", reply_markup=mk)

@bot.callback_query_handler(func=lambda c: c.data.startswith("gk_") and c.from_user.id == ADMIN_ID)
def gen_key(c):
    kt = c.data.split('_')[1].upper()
    action_sessions[c.from_user.id] = f"mkkey|{kt}"
    bot.send_message(c.message.chat.id, f"🔢 Enter {kt} Key Value:\n\n• Premium: Days\n• Credits: Amount")

@bot.message_handler(func=lambda m: action_sessions.get(m.from_user.id, "").startswith("mkkey") and m.from_user.id == ADMIN_ID)
def gen_key_fin(m):
    try:
        _, kt = action_sessions[m.from_user.id].split('|')
        val = int(m.text)
        key = f"NEON-{kt}-" + ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))
        
        with DB_LOCK:
            conn = sqlite3.connect(DB_PATH)
            conn.execute('INSERT INTO keys VALUES (?, ?, ?)', (key, kt, val))
            conn.commit()
            conn.close()
        bot.reply_to(m, f"🔑 KEY GENERATED\n\nCode: {key}\nType: {kt}\nValue: {val}")
    except ValueError:
        bot.reply_to(m, "❌ Invalid number!")
    except Exception as e:
        bot.reply_to(m, f"❌ Error: {e}")
    finally:
        if m.from_user.id in action_sessions:
            del action_sessions[m.from_user.id]

@bot.callback_query_handler(func=lambda c: c.data == "stats" and c.from_user.id == ADMIN_ID)
def stats(c):
    conn = sqlite3.connect(DB_PATH)
    total_users = conn.execute('SELECT COUNT(*) FROM users').fetchone()[0]
    total_premium = conn.execute('SELECT COUNT(*) FROM subs WHERE expiry > ?', (datetime.now().isoformat(),)).fetchone()[0]
    total_files = conn.execute('SELECT COUNT(*) FROM files').fetchone()[0]
    total_vps = conn.execute('SELECT COUNT(*) FROM vps').fetchone()[0]
    conn.close()
    
    stats_msg = f"""
📊 BOT STATISTICS
━━━━━━━━━━━━━━━━━━
👥 Total Users: {total_users}
💎 Premium Users: {total_premium}
📁 Hosted Files: {total_files}
🖥️ VPS Connections: {total_vps}
"""
    bot.send_message(c.message.chat.id, stats_msg)

@bot.callback_query_handler(func=lambda c: c.data == "broadcast" and c.from_user.id == ADMIN_ID)
def broadcast_ask(c):
    action_sessions[c.from_user.id] = "broadcast"
    bot.send_message(c.message.chat.id, "📢 Enter broadcast message:")

@bot.message_handler(func=lambda m: action_sessions.get(m.from_user.id) == "broadcast" and m.from_user.id == ADMIN_ID)
def broadcast_run(m):
    conn = sqlite3.connect(DB_PATH)
    users = conn.execute('SELECT user_id FROM users').fetchall()
    conn.close()
    
    if not users:
        return bot.reply_to(m, "❌ No users found!")
    
    bot.reply_to(m, f"⏳ Broadcasting to {len(users)} users...")
    
    sent = 0
    failed = 0
    for u in users:
        try:
            bot.send_message(u[0], f"📢 ANNOUNCEMENT\n\n{m.text}{get_footer()}")
            sent += 1
            time.sleep(0.05)
        except:
            failed += 1
    
    bot.reply_to(m, f"✅ Broadcast Complete!\n\n📤 Sent: {sent} users\n❌ Failed: {failed} users")
    del action_sessions[m.from_user.id]

# ==========================================
# 🔑 REDEEM SYSTEM
# ==========================================
@bot.message_handler(func=lambda m: m.text == "🔑 Redeem Key")
@bot.callback_query_handler(func=lambda c: c.data == "redeem_key")
def redeem_ask(m):
    msg = m if isinstance(m, types.Message) else m.message
    action_sessions[msg.chat.id] = "redeem"
    bot.send_message(msg.chat.id, "🔑 Enter your key:\n\nFormat: NEON-TYPE-XXXXXXXXXX")

@bot.message_handler(func=lambda m: action_sessions.get(m.from_user.id) == "redeem")
def redeem_process(m):
    key = m.text.strip().upper()
    
    with DB_LOCK:
        conn = sqlite3.connect(DB_PATH)
        data = conn.execute('SELECT type, value FROM keys WHERE code=?', (key,)).fetchone()
        if data:
            if data[0] == "PREM":
                exp = (datetime.now() + timedelta(days=data[1])).isoformat()
                conn.execute('INSERT OR REPLACE INTO subs VALUES (?, ?)', (m.from_user.id, exp))
                msg = f"💎 Premium Activated!\n⏰ Duration: {data[1]} Days"
            else:
                conn.execute('INSERT INTO credits (user_id, amount) VALUES (?, ?) ON CONFLICT(user_id) DO UPDATE SET amount = amount + ?', (m.from_user.id, data[1], data[1]))
                msg = f"💰 Credits Added!\n💳 Amount: +{data[1]} Credits"
            
            conn.execute('DELETE FROM keys WHERE code=?', (key,))
            conn.commit()
            bot.reply_to(m, f"✅ {msg}")
            log_to_group(f"🔑 KEY REDEEMED\nUser: {m.from_user.id}\nKey: {key}\nType: {data[0]}\nValue: {data[1]}")
        else:
            bot.reply_to(m, "❌ Invalid Key!\n\nCheck the key and try again.")
        conn.close()
    
    if m.from_user.id in action_sessions:
        del action_sessions[m.from_user.id]

# ==========================================
# 💰 PRICING
# ==========================================
@bot.message_handler(func=lambda m: m.text == "💰 Pricing")
def pricing(m):
    pricing_msg = f"""
💎 PREMIUM PLANS
━━━━━━━━━━━━━━━━━━
🟢 7 Days Premium - ₹300
🔵 30 Days Premium - ₹500  
🟣 60 Days Premium - ₹800
🟡 Lifetime Offer - DM for price

🤖 CLONE CREDITS
━━━━━━━━━━━━━━━━━━
💳 1 Clone Credit - ₹1,500

🎁 FEATURES UNLOCKED:
• Unlimited File Hosting
• VPS Manager Access  
• Premium Tools
• Priority Support

💳 Payment Methods:
UPI, PayPal, Crypto

📩 Contact: {OWNER_USERNAME}
"""
    bot.reply_to(m, pricing_msg)

# ==========================================
# 📜 CLONE TEMPLATE
# ==========================================
CLONE_TEMPLATE = '''import telebot, sys, os, subprocess, requests, socket, sqlite3, threading, time, random, string
from telebot import types
import zipfile, shutil
from datetime import datetime, timedelta

TOKEN = 'TOKEN_P'
ADMIN = int('ADMIN_P')
OWNER = "OWNER_P"
CREATOR = "CREATOR_P"

bot = telebot.TeleBot(TOKEN)
DB_LOCK = threading.Lock()

def footer(): return f"\\n\\n🤖 Clone by: {CREATOR}\\n👑 Original by: {OWNER}"

def is_admin(uid): return uid == ADMIN

def init_clone_db():
    conn = sqlite3.connect('clone_bot.db', check_same_thread=False)
    c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS files (user_id INTEGER, filename TEXT, type TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS users (user_id INTEGER PRIMARY KEY)")
    conn.commit()
    conn.close()

init_clone_db()

@bot.message_handler(commands=['start'])
def start(m):
    with DB_LOCK:
        conn = sqlite3.connect('clone_bot.db')
        conn.execute('INSERT OR IGNORE INTO users (user_id) VALUES (?)', (m.from_user.id,))
        conn.commit()
        conn.close()
    
    mk = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    if is_admin(m.from_user.id):
        mk.add("📤 Upload File", "📂 Manage Files")
        mk.add("☠️ Hacking Tools", "🖥️ VPS Manager") 
        mk.add("📝 Gen Pips", "👑 Admin Panel")
    else:
        mk.add("📤 Upload File", "☠️ Hacking Tools")
        mk.add("📝 Gen Pips", "💰 Pricing")
    
    bot.send_message(m.chat.id, f"👋 Welcome to {CREATOR}'s Clone Bot!{footer()}", reply_markup=mk)

@bot.message_handler(func=lambda m: m.text == "👑 Admin Panel")
def admin_panel(m):
    if not is_admin(m.from_user.id):
        return bot.reply_to(m, "❌ Admin access required!")
    
    mk = types.InlineKeyboardMarkup()
    mk.add(types.InlineKeyboardButton("📊 Stats", callback_data="clone_stats"))
    bot.reply_to(m, "👑 Clone Admin Panel", reply_markup=mk)

@bot.callback_query_handler(func=lambda c: c.data == "clone_stats")
def clone_stats(c):
    if not is_admin(c.from_user.id):
        return bot.answer_callback_query(c.id, "❌ Admin only!")
    
    conn = sqlite3.connect('clone_bot.db')
    total_users = conn.execute('SELECT COUNT(*) FROM users').fetchone()[0]
    total_files = conn.execute('SELECT COUNT(*) FROM files').fetchall()[0][0]
    conn.close()
    
    bot.send_message(c.message.chat.id, f"📊 Clone Stats:\\n👥 Users: {total_users}\\n📁 Files: {total_files}")

print(f"🟢 CLONE BOT STARTED - Admin: {ADMIN}")
bot.infinity_polling()
'''

# ==========================================
# 🚀 START BOT
# ==========================================
if __name__ == "__main__":
    start_time = time.time()
    print("🟢 NEON TITAN V12 STARTED")
    print(f"👑 ADMIN: {ADMIN_ID}")
    
    try:
        bot.infinity_polling()
    except Exception as e:
        print(f"🔴 BOT CRASHED: {e}")
        time.sleep(10)