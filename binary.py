# c2bin_bot.py
import logging
import os
import shutil
import asyncio
import sqlite3
from contextlib import closing
from aiogram import Bot, Dispatcher, types
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, InputFile
from aiogram.utils import executor
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters import Command
from aiogram.contrib.fsm_storage.memory import MemoryStorage
from aiogram.utils.exceptions import ChatNotFound
import subprocess
import tempfile
import stat
import resource
from datetime import datetime

# ========== CONFIG ==========

BOT_TOKEN = "8455118674:AAH6EXHXsS-rZSpfOH73L6wEVytwGq1ke10"
# The channel username (with @) that users must join, e.g. "@NEONBOTS_X_MODS"
FORCE_CHANNEL_USERNAME = "@NEONBOTS_X_MODS"

# Admin(s) - the number you provided. If you want multiple admins, add them here as ints.
ADMIN_IDS = [7723674846]

# Owner handle to mention in admin notifications
OWNER_HANDLE = "@NEOBLAADE70"

# Maximum allowed source size in bytes (e.g., 200KB)
MAX_SOURCE_SIZE = 200 * 1024

# Where uploads & outputs are stored (permanent storage)
WORK_DIR = "uploads"
os.makedirs(WORK_DIR, exist_ok=True)

# SQLite DB file
DB_FILE = "c2bin_bot.db"

# Broadcast state
broadcast_state = {}

# ===========================

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Use MemoryStorage for FSM
storage = MemoryStorage()
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(bot, storage=storage)

# --- Database helpers ---
def init_db():
    with closing(sqlite3.connect(DB_FILE)) as conn:
        cur = conn.cursor()
        cur.execute("""CREATE TABLE IF NOT EXISTS users (
                        user_id INTEGER PRIMARY KEY,
                        username TEXT,
                        first_name TEXT,
                        last_name TEXT,
                        joined_at TEXT,
                        last_active TEXT
                    )""")
        cur.execute("""CREATE TABLE IF NOT EXISTS uploads (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER,
                        username TEXT,
                        filename TEXT,
                        saved_path TEXT,
                        binary_path TEXT,
                        status TEXT,
                        uploaded_at TEXT,
                        file_size INTEGER
                    )""")
        conn.commit()

def add_user(user: types.User):
    with closing(sqlite3.connect(DB_FILE)) as conn:
        cur = conn.cursor()
        cur.execute("""INSERT OR REPLACE INTO users 
                    (user_id, username, first_name, last_name, joined_at, last_active) 
                    VALUES (?, ?, ?, ?, ?, ?)""",
                    (user.id, user.username or "", user.first_name or "", 
                     user.last_name or "", datetime.utcnow().isoformat(),
                     datetime.utcnow().isoformat()))
        conn.commit()

def update_user_activity(user_id: int):
    with closing(sqlite3.connect(DB_FILE)) as conn:
        cur = conn.cursor()
        cur.execute("UPDATE users SET last_active = ? WHERE user_id = ?",
                    (datetime.utcnow().isoformat(), user_id))
        conn.commit()

def add_upload_record(user: types.User, filename, saved_path, binary_path, status, file_size=0):
    with closing(sqlite3.connect(DB_FILE)) as conn:
        cur = conn.cursor()
        cur.execute("""INSERT INTO uploads 
                    (user_id, username, filename, saved_path, binary_path, status, uploaded_at, file_size) 
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                    (user.id, user.username or "", filename, saved_path or "", 
                     binary_path or "", status, datetime.utcnow().isoformat(), file_size))
        conn.commit()
        return cur.lastrowid

def get_all_users():
    with closing(sqlite3.connect(DB_FILE)) as conn:
        cur = conn.cursor()
        cur.execute("SELECT user_id FROM users")
        return [r[0] for r in cur.fetchall()]

def get_user_count():
    with closing(sqlite3.connect(DB_FILE)) as conn:
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM users")
        return cur.fetchone()[0]

def get_upload_count():
    with closing(sqlite3.connect(DB_FILE)) as conn:
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM uploads")
        return cur.fetchone()[0]

def list_uploads(limit=50):
    with closing(sqlite3.connect(DB_FILE)) as conn:
        cur = conn.cursor()
        cur.execute("""SELECT id, user_id, username, filename, status, uploaded_at, file_size 
                    FROM uploads ORDER BY uploaded_at DESC LIMIT ?""", (limit,))
        return cur.fetchall()

def get_user_uploads(user_id: int, limit=10):
    with closing(sqlite3.connect(DB_FILE)) as conn:
        cur = conn.cursor()
        cur.execute("""SELECT id, filename, status, uploaded_at 
                    FROM uploads WHERE user_id = ? ORDER BY uploaded_at DESC LIMIT ?""", 
                    (user_id, limit))
        return cur.fetchall()

# --- Utility: check channel membership ---
async def is_member_of_channel(user_id: int):
    try:
        member = await bot.get_chat_member(FORCE_CHANNEL_USERNAME, user_id)
        return member.status not in ("left", "kicked")
    except ChatNotFound:
        # Channel not found or bot can't access, assume False
        return False
    except Exception as e:
        logger.exception("Error checking channel membership: %s", e)
        return False

# --- Resource limit helper for compilation (preexec_fn) ---
def set_limits():
    # Called in child process before executing gcc
    # Limit CPU time to 30 seconds
    resource.setrlimit(resource.RLIMIT_CPU, (30, 30))
    # Limit address space (virtual memory) (e.g., 512MB)
    resource.setrlimit(resource.RLIMIT_AS, (512 * 1024 * 1024, 512 * 1024 * 1024))
    # Limit file size to 50MB
    resource.setrlimit(resource.RLIMIT_FSIZE, (50 * 1024 * 1024, 50 * 1024 * 1024))
    # Limit number of processes
    resource.setrlimit(resource.RLIMIT_NPROC, (50, 50))

# --- Inline keyboards ---
def main_kb():
    kb = InlineKeyboardMarkup(row_width=2)
    kb.add(InlineKeyboardButton("📤 Upload C → Compile", callback_data="upload_c"))
    kb.add(InlineKeyboardButton("📁 My Uploads", callback_data="my_uploads"),
           InlineKeyboardButton("🛠️ Terminal", callback_data="terminal"))
    return kb

def admin_kb():
    kb = InlineKeyboardMarkup(row_width=2)
    kb.add(InlineKeyboardButton("📢 Broadcast Message", callback_data="admin_broadcast"))
    kb.add(InlineKeyboardButton("📊 List Recent Uploads", callback_data="admin_list_uploads"))
    kb.add(InlineKeyboardButton("👥 User Statistics", callback_data="admin_stats"))
    kb.add(InlineKeyboardButton("📂 List All Users", callback_data="admin_list_users"))
    kb.add(InlineKeyboardButton("🧹 Cleanup Files", callback_data="admin_cleanup"))
    return kb

def terminal_kb():
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("🔙 Back", callback_data="back_to_main"))
    return kb

# ========== Handlers ==========

@dp.message_handler(commands=["start"])
async def cmd_start(message: types.Message):
    user = message.from_user
    add_user(user)
    
    welcome_text = (
        "👋 *Welcome to C Compiler Bot!*\n\n"
        "I can compile your C code into executable binaries.\n\n"
        "⚠️ *Requirements:*\n"
        f"1. Join our channel: {FORCE_CHANNEL_USERNAME}\n"
        "2. Upload only `.c` files\n"
        "3. Max file size: 200KB\n\n"
        "✨ *Features:*\n"
        "• Unlimited compilations\n"
        "• File storage\n"
        "• Kali Linux terminal commands\n"
        "• Admin broadcast system\n\n"
        f"Owner: {OWNER_HANDLE}"
    )
    
    await message.answer(welcome_text, reply_markup=main_kb(), parse_mode="Markdown")

@dp.callback_query_handler(lambda c: c.data == "upload_c")
async def cb_upload_c(callback_query: types.CallbackQuery):
    user = callback_query.from_user
    add_user(user)
    update_user_activity(user.id)
    
    # Check channel membership
    if not await is_member_of_channel(user.id):
        await bot.answer_callback_query(callback_query.id, 
                                       text="❌ You must join the channel first!", 
                                       show_alert=True)
        await bot.send_message(user.id, 
                              f"📢 Please join {FORCE_CHANNEL_USERNAME} first and then try again.\n\n"
                              f"After joining, press /start")
        return
    
    await bot.answer_callback_query(callback_query.id)
    await bot.send_message(user.id, 
                          "📤 *Send me your C source file as a document* (not as text).\n\n"
                          f"📏 *Max size:* {MAX_SOURCE_SIZE // 1024} KB\n"
                          "✅ *Supported:* .c files only",
                          parse_mode="Markdown")

@dp.message_handler(content_types=types.ContentTypes.DOCUMENT)
async def handle_document(message: types.Message):
    user = message.from_user
    add_user(user)
    update_user_activity(user.id)

    # Check channel membership
    if not await is_member_of_channel(user.id):
        await message.reply(f"❌ You must join {FORCE_CHANNEL_USERNAME} before using this bot.")
        return

    doc = message.document
    filename = doc.file_name or "source.c"
    
    # Validate file extension
    if not filename.lower().endswith(".c"):
        await message.reply("❌ Please upload a file with `.c` extension only.")
        return

    # Validate file size
    if doc.file_size and doc.file_size > MAX_SOURCE_SIZE:
        await message.reply(f"❌ File too large. Max size allowed: {MAX_SOURCE_SIZE // 1024} KB")
        return

    # Download the file
    msg = await message.reply("⬇️ Downloading file...")
    
    # Create user-specific directory for permanent storage
    user_dir = os.path.join(WORK_DIR, str(user.id))
    os.makedirs(user_dir, exist_ok=True)
    
    # Generate unique filename with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    base_name = os.path.splitext(filename)[0]
    unique_filename = f"{base_name}_{timestamp}.c"
    source_path = os.path.join(user_dir, unique_filename)
    
    try:
        # Download file
        await doc.download(destination_file=source_path)
        
        # Add upload record
        record_id = add_upload_record(user, unique_filename, source_path, "", "received", doc.file_size or 0)
        
        # Notify admin
        notify_text = (
            f"📥 *New Upload*\n"
            f"👤 User: @{user.username or 'N/A'} (ID: `{user.id}`)\n"
            f"📁 File: `{unique_filename}`\n"
            f"📏 Size: {doc.file_size // 1024 if doc.file_size else 0} KB\n"
            f"🆔 Record ID: `{record_id}`"
        )
        
        for admin_id in ADMIN_IDS:
            try:
                await bot.send_message(admin_id, notify_text, parse_mode="Markdown")
            except Exception as e:
                logger.error(f"Failed to notify admin {admin_id}: {e}")

        await msg.edit_text("⚙️ Compiling... Please wait...")
        
        # Compile
        binary_name = f"{base_name}_{timestamp}"
        binary_path = os.path.join(user_dir, binary_name)
        
        compile_success, compile_output = await compile_c(source_path, binary_path)
        
        # Update upload record
        add_upload_record(user, unique_filename, source_path, 
                         binary_path if compile_success else "", 
                         "compiled" if compile_success else "failed", 
                         doc.file_size or 0)

        if compile_success:
            # Make binary executable
            os.chmod(binary_path, 0o755)
            
            # Send success message with binary
            success_text = (
                "✅ *Compilation Successful!*\n\n"
                "📦 *Details:*\n"
                f"• File: `{unique_filename}`\n"
                f"• Binary: `{binary_name}`\n"
                "• Status: Ready to execute\n\n"
                "⬇️ *Download your binary below:*"
            )
            
            await message.reply(success_text, parse_mode="Markdown")
            await bot.send_document(user.id, InputFile(binary_path, filename=binary_name))
            await msg.delete()
            
        else:
            # Send error message
            error_text = (
                "❌ *Compilation Failed!*\n\n"
                "📝 *Error Output:*\n"
                f"```\n{compile_output[:1500]}\n```"
            )
            await message.reply(error_text, parse_mode="Markdown")
            await msg.delete()

    except Exception as e:
        logger.exception("Error handling document: %s", e)
        await message.reply("❌ An error occurred while processing your file.")
        if 'msg' in locals():
            await msg.delete()

@dp.callback_query_handler(lambda c: c.data == "my_uploads")
async def cb_my_uploads(callback_query: types.CallbackQuery):
    user = callback_query.from_user
    update_user_activity(user.id)
    
    uploads = get_user_uploads(user.id, limit=10)
    
    if not uploads:
        text = "📭 You haven't uploaded any files yet."
    else:
        text = "📁 *Your Recent Uploads:*\n\n"
        for idx, upload in enumerate(uploads, 1):
            upload_id, filename, status, uploaded_at = upload
            date_str = datetime.fromisoformat(uploaded_at).strftime("%Y-%m-%d %H:%M")
            status_icon = "✅" if status == "compiled" else "❌"
            text += f"{idx}. `{filename}`\n   📅 {date_str} {status_icon} {status}\n\n"
        
        text += f"Total: {len(uploads)} files"
    
    await bot.answer_callback_query(callback_query.id)
    await bot.send_message(user.id, text, parse_mode="Markdown")

@dp.callback_query_handler(lambda c: c.data == "terminal")
async def cb_terminal(callback_query: types.CallbackQuery):
    user = callback_query.from_user
    
    # Check if user is admin for terminal access
    if user.id not in ADMIN_IDS:
        await bot.answer_callback_query(callback_query.id, 
                                       text="❌ Terminal access is for admins only!", 
                                       show_alert=True)
        return
    
    await bot.answer_callback_query(callback_query.id)
    
    terminal_info = (
        "🖥️ *Kali Linux Terminal*\n\n"
        "⚠️ *Warning:* This is a powerful tool. Use with caution!\n\n"
        "*Available Commands:*\n"
        "• `ls` - List files\n"
        "• `pwd` - Current directory\n"
        "• `whoami` - Current user\n"
        "• `ps` - Process status\n"
        "• `df` - Disk usage\n"
        "• `free` - Memory usage\n"
        "• Custom shell commands\n\n"
        "📝 *Send any terminal command as a message*"
    )
    
    await bot.send_message(user.id, terminal_info, 
                          reply_markup=terminal_kb(), 
                          parse_mode="Markdown")

@dp.callback_query_handler(lambda c: c.data == "back_to_main")
async def cb_back_to_main(callback_query: types.CallbackQuery):
    await bot.answer_callback_query(callback_query.id)
    await cmd_start(types.Message(chat=types.Chat(id=callback_query.from_user.id), 
                                 from_user=callback_query.from_user))

@dp.message_handler(commands=["terminal"])
async def cmd_terminal(message: types.Message):
    if message.from_user.id not in ADMIN_IDS:
        await message.reply("❌ This command is for admins only!")
        return
    
    await cb_terminal(types.CallbackQuery(id="cmd", from_user=message.from_user, chat_instance="cmd"))

# Terminal command handler for admins
@dp.message_handler(lambda m: m.from_user.id in ADMIN_IDS and not m.text.startswith('/'))
async def handle_terminal_command(message: types.Message):
    command = message.text.strip()
    
    if not command:
        return
    
    # Skip if it's a regular chat message
    if len(command.split()) > 5:  # Assuming commands are short
        return
    
    msg = await message.reply("🖥️ Executing command...")
    
    try:
        # Execute command with timeout
        proc = await asyncio.create_subprocess_shell(
            command,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            shell=True,
            executable='/bin/bash'
        )
        
        stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=30)
        
        output = ""
        if stdout:
            output += stdout.decode('utf-8', errors='ignore')
        if stderr:
            output += "\nErrors:\n" + stderr.decode('utf-8', errors='ignore')
        
        if not output:
            output = "Command executed successfully (no output)"
        
        # Truncate if too long
        if len(output) > 3000:
            output = output[:3000] + "\n... [truncated]"
        
        result_text = f"💻 *Command:* `{command}`\n\n📤 *Output:*\n```\n{output}\n```"
        
        await msg.edit_text(result_text, parse_mode="Markdown")
        
    except asyncio.TimeoutError:
        await msg.edit_text(f"⏱️ Command timed out: `{command}`")
    except Exception as e:
        await msg.edit_text(f"❌ Error executing command: `{command}`\n\nError: {str(e)}")

async def compile_c(source_path: str, binary_path: str):
    """
    Compile C source into binary_path using gcc.
    Returns (success: bool, output: str)
    """
    # Build gcc command with security flags
    cmd = [
        "gcc", source_path, "-o", binary_path,
        "-O2", "-std=gnu11",
        "-fstack-protector-strong",
        "-D_FORTIFY_SOURCE=2",
        "-Wformat", "-Wformat-security"
    ]
    
    try:
        proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            preexec_fn=set_limits
        )
        
        try:
            stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=30)
        except asyncio.TimeoutError:
            proc.kill()
            return False, "Compilation timed out after 30 seconds."
        
        stdout = stdout.decode(errors="ignore")
        stderr = stderr.decode(errors="ignore")
        
        if proc.returncode == 0:
            return True, stdout + stderr
        else:
            return False, stdout + stderr
    except Exception as e:
        logger.exception("Compilation error: %s", e)
        return False, str(e)

# --- Admin commands ---
def is_admin(user_id: int):
    return user_id in ADMIN_IDS

@dp.message_handler(commands=["admin"])
async def cmd_admin(message: types.Message):
    if not is_admin(message.from_user.id):
        await message.reply("❌ You are not authorized to access admin commands.")
        return
    
    stats_text = (
        "👑 *Admin Panel*\n\n"
        f"📊 *Statistics:*\n"
        f"• Total Users: `{get_user_count()}`\n"
        f"• Total Uploads: `{get_upload_count()}`\n"
        f"• Storage Used: `{get_storage_usage()} MB`\n\n"
        "🛠️ *Admin Tools:*"
    )
    
    await message.reply(stats_text, reply_markup=admin_kb(), parse_mode="Markdown")

def get_storage_usage():
    total_size = 0
    for dirpath, dirnames, filenames in os.walk(WORK_DIR):
        for f in filenames:
            fp = os.path.join(dirpath, f)
            total_size += os.path.getsize(fp)
    return round(total_size / (1024 * 1024), 2)

@dp.callback_query_handler(lambda c: c.data and c.data.startswith("admin_"))
async def cb_admin_actions(callback_query: types.CallbackQuery, state: FSMContext):
    user = callback_query.from_user
    if not is_admin(user.id):
        await bot.answer_callback_query(callback_query.id, text="❌ Unauthorized", show_alert=True)
        return
    
    data = callback_query.data
    
    if data == "admin_broadcast":
        await bot.send_message(user.id, 
                              "📢 *Broadcast System*\n\n"
                              "Send the message you want to broadcast to all users.\n\n"
                              "💡 *Tips:*\n"
                              "• Use Markdown for formatting\n"
                              "• Add emojis for engagement\n"
                              "• Keep it clear and concise\n\n"
                              "Type `cancel` to cancel.",
                              parse_mode="Markdown")
        
        # Set state for broadcast
        await state.set_state("broadcast_message")
        broadcast_state[user.id] = {"stage": "waiting_for_message"}
        
    elif data == "admin_list_uploads":
        rows = list_uploads(25)
        if not rows:
            await bot.send_message(user.id, "📭 No uploads recorded yet.")
            return
        
        text = "📊 *Recent Uploads (25 latest):*\n\n"
        for r in rows:
            upload_id, user_id, username, filename, status, uploaded_at, file_size = r
            date_str = datetime.fromisoformat(uploaded_at).strftime("%m/%d %H:%M")
            status_icon = "✅" if status == "compiled" else "❌"
            text += (f"🆔 `{upload_id}` | 👤 @{username or user_id}\n"
                    f"📁 `{filename}`\n"
                    f"📏 {file_size//1024 if file_size else 0}KB | {date_str} {status_icon}\n\n")
        
        text += f"Total shown: {len(rows)}"
        await bot.send_message(user.id, text, parse_mode="Markdown")
        
    elif data == "admin_stats":
        total_users = get_user_count()
        total_uploads = get_upload_count()
        storage_used = get_storage_usage()
        
        stats_text = (
            "📈 *Bot Statistics*\n\n"
            f"• 👥 Total Users: `{total_users}`\n"
            f"• 📁 Total Uploads: `{total_uploads}`\n"
            f"• 💾 Storage Used: `{storage_used} MB`\n"
            f"• 🗂️ Work Directory: `{WORK_DIR}/`\n"
            f"• 🗄️ Database: `{DB_FILE}`\n\n"
            f"👑 Admins: {len(ADMIN_IDS)}\n"
            f"📢 Channel: {FORCE_CHANNEL_USERNAME}"
        )
        
        await bot.send_message(user.id, stats_text, parse_mode="Markdown")
        
    elif data == "admin_list_users":
        users = get_all_users()
        if not users:
            await bot.send_message(user.id, "👥 No users registered yet.")
            return
        
        text = f"👥 *Total Users: {len(users)}*\n\n"
        text += "User IDs:\n```\n"
        
        # Display in chunks of 20
        for i in range(0, len(users), 20):
            chunk = users[i:i+20]
            text += ", ".join(map(str, chunk)) + "\n"
            
        text += "```"
        await bot.send_message(user.id, text, parse_mode="Markdown")
        
    elif data == "admin_cleanup":
        # Ask for confirmation
        kb = InlineKeyboardMarkup()
        kb.add(InlineKeyboardButton("✅ Yes, Cleanup", callback_data="admin_cleanup_confirm"))
        kb.add(InlineKeyboardButton("❌ Cancel", callback_data="admin_cancel"))
        
        await bot.send_message(user.id,
                              "🧹 *Cleanup Files*\n\n"
                              "This will delete all temporary files older than 7 days.\n"
                              "User uploads will NOT be deleted.\n\n"
                              "Are you sure?",
                              reply_markup=kb,
                              parse_mode="Markdown")
    
    elif data == "admin_cleanup_confirm":
        await perform_cleanup(user.id)
        
    elif data == "admin_cancel":
        await bot.send_message(user.id, "❌ Cleanup cancelled.")
    
    await bot.answer_callback_query(callback_query.id)

async def perform_cleanup(admin_id: int):
    msg = await bot.send_message(admin_id, "🧹 Cleaning up temporary files...")
    
    deleted_count = 0
    deleted_size = 0
    
    try:
        # Find and delete files older than 7 days in temp directories
        for root, dirs, files in os.walk(WORK_DIR):
            for file in files:
                file_path = os.path.join(root, file)
                try:
                    # Get file age
                    stat_info = os.stat(file_path)
                    file_age = datetime.now().timestamp() - stat_info.st_mtime
                    
                    # Delete if older than 7 days (604800 seconds)
                    if file_age > 604800:
                        file_size = os.path.getsize(file_path)
                        os.remove(file_path)
                        deleted_count += 1
                        deleted_size += file_size
                except Exception as e:
                    logger.error(f"Error deleting {file_path}: {e}")
        
        result_text = (
            f"✅ *Cleanup Complete!*\n\n"
            f"• 🗑️ Files Deleted: `{deleted_count}`\n"
            f"• 📏 Space Freed: `{round(deleted_size / (1024*1024), 2)} MB`\n\n"
            f"📁 User uploads are preserved."
        )
        
        await msg.edit_text(result_text, parse_mode="Markdown")
        
    except Exception as e:
        await msg.edit_text(f"❌ Cleanup failed: {str(e)}")

# Broadcast message handler
@dp.message_handler(state="broadcast_message")
async def handle_broadcast_message(message: types.Message, state: FSMContext):
    if message.text.lower() == 'cancel':
        await state.finish()
        await message.reply("❌ Broadcast cancelled.")
        return
    
    broadcast_text = message.text
    users = get_all_users()
    total_users = len(users)
    
    # Ask for confirmation
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("✅ Send Broadcast", callback_data=f"confirm_broadcast:{message.message_id}"))
    kb.add(InlineKeyboardButton("❌ Cancel", callback_data="cancel_broadcast"))
    
    preview_text = (
        f"📢 *Broadcast Preview*\n\n"
        f"*Message:*\n{broadcast_text}\n\n"
        f"*Recipients:* {total_users} users\n\n"
        f"Are you sure you want to send this broadcast?"
    )
    
    await message.reply(preview_text, reply_markup=kb, parse_mode="Markdown")
    await state.finish()

@dp.callback_query_handler(lambda c: c.data and c.data.startswith("confirm_broadcast:"))
async def cb_confirm_broadcast(callback_query: types.CallbackQuery):
    user = callback_query.from_user
    if not is_admin(user.id):
        await bot.answer_callback_query(callback_query.id, text="❌ Unauthorized", show_alert=True)
        return
    
    # Extract message ID from callback data
    message_id = int(callback_query.data.split(":")[1])
    
    try:
        # Get the original broadcast message
        original_msg = await bot.get_message(user.id, message_id)
        broadcast_text = original_msg.text
        
        await bot.answer_callback_query(callback_query.id, text="📤 Starting broadcast...")
        
        progress_msg = await bot.send_message(user.id, "📤 Sending broadcast...\n\n0% complete")
        
        users = get_all_users()
        total = len(users)
        sent = 0
        failed = 0
        
        for idx, user_id in enumerate(users):
            try:
                await bot.send_message(user_id, 
                                      f"📢 *Broadcast from Admin*\n\n{broadcast_text}",
                                      parse_mode="Markdown")
                sent += 1
                
                # Update progress every 10 messages
                if idx % 10 == 0:
                    percent = (idx + 1) * 100 // total
                    await progress_msg.edit_text(f"📤 Sending broadcast...\n\n{percent}% complete")
                
                # Small delay to avoid rate limiting
                await asyncio.sleep(0.1)
                
            except Exception as e:
                failed += 1
                logger.error(f"Failed to send to {user_id}: {e}")
        
        # Final report
        report_text = (
            f"✅ *Broadcast Complete!*\n\n"
            f"📊 *Statistics:*\n"
            f"• Total Recipients: `{total}`\n"
            f"• ✅ Successfully Sent: `{sent}`\n"
            f"• ❌ Failed: `{failed}`\n"
            f"• 📈 Success Rate: `{round(sent/total*100, 1)}%`\n\n"
            f"⏱️ Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )
        
        await progress_msg.edit_text(report_text, parse_mode="Markdown")
        
    except Exception as e:
        await bot.send_message(user.id, f"❌ Broadcast failed: {str(e)}")

@dp.callback_query_handler(lambda c: c.data == "cancel_broadcast")
async def cb_cancel_broadcast(callback_query: types.CallbackQuery):
    await bot.answer_callback_query(callback_query.id, text="❌ Broadcast cancelled")
    await bot.send_message(callback_query.from_user.id, "❌ Broadcast cancelled.")

@dp.message_handler(commands=["help"])
async def cmd_help(message: types.Message):
    help_text = (
        "ℹ️ *Help & Usage*\n\n"
        "*Basic Commands:*\n"
        "• `/start` - Start bot & show menu\n"
        "• `/help` - Show this help message\n"
        "• `/admin` - Admin panel (admins only)\n"
        "• `/terminal` - Terminal access (admins only)\n\n"
        "*How to Use:*\n"
        "1. Click 'Upload C → Compile' button\n"
        "2. Send your `.c` file (max 200KB)\n"
        "3. Wait for compilation\n"
        "4. Download your binary\n\n"
        "*Features:*\n"
        "• Unlimited compilations\n"
        "• File storage\n"
        "• Kali Linux terminal (admin)\n"
        "• Broadcast system (admin)\n\n"
        f"📢 Channel: {FORCE_CHANNEL_USERNAME}\n"
        f"👑 Owner: {OWNER_HANDLE}"
    )
    
    await message.reply(help_text, parse_mode="Markdown")

# Catch-all text handler
@dp.message_handler(content_types=types.ContentTypes.TEXT)
async def text_handler(message: types.Message):
    if message.text.startswith("/"):
        return
    
    # Check if admin is using terminal
    if message.from_user.id in ADMIN_IDS:
        # Let terminal handler handle it
        return
    
    await message.reply("💡 Use the buttons below or send a `.c` file directly.", reply_markup=main_kb())

# ========== Start Bot ==========
if __name__ == "__main__":
    init_db()
    logger.info("✅ Bot starting...")
    logger.info(f"👑 Admins: {ADMIN_IDS}")
    logger.info(f"📢 Channel: {FORCE_CHANNEL_USERNAME}")
    logger.info(f"💾 Storage: {WORK_DIR}/")
    
    try:
        executor.start_polling(dp, skip_updates=True)
    except Exception as e:
        logger.error(f"Failed to start bot: {e}")