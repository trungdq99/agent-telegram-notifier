#!/usr/bin/env python3
"""
Test Telegram Notification Script
Kiểm tra cấu hình Telegram Bot Token và Chat ID trong file .env.
"""

import sys
import os

# Import từ notify.py
from notify import load_env, send_telegram, resolve_chat_id, resolve_thread_id, get_git_info

def main():
    print("=" * 60)
    print("🤖 KIỂM TRA CẤU HÌNH TELEGRAM BOT CHO AGENT NOTIFIER")
    print("=" * 60)

    import argparse
    parser = argparse.ArgumentParser(description="Test Telegram Notification Script")
    parser.add_argument("--cwd", help="Path to project directory to test project routing (e.g. dev or marketing project)")
    parser.add_argument("--thread-id", help="Topic / Thread ID to test sending notification into (e.g. 2, 4)")
    parser.add_argument("--chat-id", help="Override chat ID for testing")
    parser.add_argument("--env-file", help="Path to custom .env file")
    args = parser.parse_args()

    config = load_env(args.env_file)
    token = config.get("TELEGRAM_BOT_TOKEN", "").strip()
    
    git_info = get_git_info(args.cwd) if args.cwd else None
    chat_id = resolve_chat_id(config, cwd=args.cwd, git_info=git_info, cli_chat_id=args.chat_id)
    thread_id = resolve_thread_id(config, cwd=args.cwd, git_info=git_info, cli_thread_id=args.thread_id)

    if not token or token == "your_bot_token_here":
        print("\n❌ LỖI: Chưa cấu hình TELEGRAM_BOT_TOKEN trong file .env!")
        print("👉 Hướng dẫn lấy Token:")
        print("   1. Mở Telegram, tìm kiếm bot '@BotFather'")
        print("   2. Gửi lệnh: /newbot và làm theo hướng dẫn")
        print("   3. Sao chép chuỗi HTTP API Token và dán vào file .env:")
        print("      TELEGRAM_BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrSTUvwxYZ\n")
        sys.exit(1)

    if not chat_id or chat_id == "your_chat_id_here":
        print("\n❌ LỖI: Chưa cấu hình TELEGRAM_CHAT_ID trong file .env!")
        print("👉 Hướng dẫn lấy Chat ID:")
        print("   - Chat cá nhân: Mở @userinfobot hoặc @RawDataBot để lấy ID tài khoản (ví dụ: 987654321).")
        print("   - Nhóm (Group/Supergroup): Thêm bot vào nhóm và cấp quyền Admin.")
        print("     Copy liên kết tin nhắn trong nhóm để lấy ID nhóm (ví dụ: -1002456789012).\n")
        sys.exit(1)

    print(f"\n[+] Token: {token[:8]}...{token[-5:]}")
    print(f"[+] Chat ID: {chat_id}")
    if thread_id:
        print(f"[+] Topic / Thread ID: {thread_id}")

    print("\n⏳ Đang gửi tin nhắn thử nghiệm tới Telegram...")

    test_message = (
        "🎉 <b>Test Thông Báo Telegram Thành Công!</b>\n\n"
        "🤖 <b>Hệ thống:</b> <code>Agent Telegram Notifier</code>\n"
        + (f"📌 <b>Topic ID:</b> <code>{thread_id}</code>\n" if thread_id else "")
        + "📱 <b>Trạng thái:</b> Sẵn sàng nhận thông báo khi Agent hoàn thành task!\n"
        "🚀 Chúc bạn làm việc hiệu quả cùng các Agent."
    )

    ok, res = send_telegram(token, chat_id, test_message, thread_id)

    if ok:
        print("\n" + "=" * 60)
        print("✅ THÀNH CÔNG! Đã gửi tin nhắn test tới Telegram.")
        if thread_id:
            print(f"👉 Đã gửi vào Topic #{thread_id} trong nhóm.")
        print("Vui lòng mở ứng dụng Telegram để kiểm tra thông báo!")
        print("=" * 60 + "\n")
    else:
        print("\n" + "=" * 60)
        print(f"❌ THẤT BẠI: {res}")
        print("=" * 60)
        print("\n👉 Các nguyên nhân phổ biến:")
        if "message thread not found" in str(res).lower():
            print(f" - Thread ID '{thread_id}' không tồn tại trong Group này. Hãy kiểm tra lại ID của Topic.")
        elif "Unauthorized" in str(res):
            print(" - Token bot không hợp lệ hoặc đã bị revoke. Hãy kiểm tra lại với @BotFather.")
        elif "chat not found" in str(res) or "Forbidden" in str(res) or "bot was kicked" in str(res).lower():
            print(" - Bot chưa được thêm vào Group, hoặc chưa được cấp quyền Admin trong Group.")
            print("   => Hãy vào Group Settings -> Administrators -> Thêm Bot làm Admin.")
            print("   (Nếu là chat cá nhân: bạn cần bấm START (/start) với bot trước).")
        elif "wrong persistent file" in str(res) or "bad request" in str(res).lower():
            print(" - Chat ID hoặc Topic ID không đúng định dạng.")
            print("   * Chú ý: Chat ID của Group luôn có dấu trừ và số -100 ở đầu (ví dụ: -1002456789012).")
        else:
            print(" - Kiểm tra kết nối Internet hoặc cấu hình proxy/VPN.")
        print()
        sys.exit(1)

if __name__ == "__main__":
    main()
