"""
handlers.py - Nơi nhận và xử lý các sự kiện từ Telegram
"""
import logging
from telegram import Update
from telegram.ext import ContextTypes
from telegram.constants import ChatAction

from bot.gemini_agent import agent

logger = logging.getLogger(__name__)

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Xử lý lệnh /start"""
    user = update.effective_user
    user_id = user.id
    
    # Reset ngữ cảnh khi bắt đầu mới
    agent.reset_context(user_id)
    
    welcome_text = (
        f"Xin chào {user.first_name} 👋\n\n"
        f"Tôi là bot AI được trang bị mô hình bộ nhớ ngữ cảnh.\n"
        f"Hãy nhắn tin cho tôi bất cứ điều gì bạn muốn hỏi!\n\n"
        f"Lệnh hỗ trợ:\n"
        f"/reset - Xóa trí nhớ của tôi về bạn\n"
        f"/stats - Xem thống kê bộ nhớ"
    )
    await update.message.reply_text(welcome_text)
    logger.info(f"🆕 User {user_id} ({user.first_name}) started the bot.")

async def reset_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Xử lý lệnh /reset - clear context"""
    user_id = update.effective_user.id
    agent.reset_context(user_id)
    await update.message.reply_text("🧹 Đã xóa toàn bộ bộ nhớ ngữ cảnh! Hãy bắt đầu chủ đề mới.")

async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Xử lý lệnh /stats - xem trạng thái session"""
    user_id = update.effective_user.id
    stats = agent.get_stats(user_id)
    
    msg_count = stats.get('messages', 0) // 2  # Chia 2 vì lưu cả user và model
    status_text = (
        f"📊 **Trạng thái AI của bạn:**\n"
        f"- Số tin đã mémorize: {msg_count} cặp\n"
        f"- Trạng thái: {'Đã reset' if msg_count == 0 else 'Đang nhớ'}\n"
        f"- Sẽ quên nếu im lặng hơn 1 giờ\n"
    )
    await update.message.reply_markdown(status_text)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Xử lý mọi tin nhắn text gửi đến"""
    if not update.message or not update.message.text:
        return

    user_id = update.effective_user.id
    text = update.message.text

    # Báo trạng thái đang gõ chữ cho user thấy
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action=ChatAction.TYPING)

    # Đưa vào AI xử lý
    ai_reply = await agent.chat(user_id, text)

    # Gửi kết quả lại
    # Ghi chú: Có thể thêm logic parse markdown nếu bot gửi về lỗi markdown, 
    # nhưng mặc định reply_text xử lý khá tốt text thô.
    await update.message.reply_text(ai_reply)

# (Tùy chọn) Xử lý dọn dẹp bộ nhớ định kỳ. 
# Sẽ được gọi bởi JobQueue trong main.py
async def cleanup_job(context: ContextTypes.DEFAULT_TYPE):
    """Được chạy tự động định kỳ để dọn dẹp ram."""
    agent.cleanup_expired_sessions()
