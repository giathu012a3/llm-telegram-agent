import logging
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters

from bot import config, start_command, reset_command, stats_command, handle_message, cleanup_job

# Bật logging cơ bản để debug
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

def main():
    """Khởi động bot."""
    logger.info("🚀 Đang khởi động Bot Telegram...")
    
    # Khởi tạo application của PTB v20+
    application = ApplicationBuilder().token(config.TELEGRAM_BOT_TOKEN).build()

    # Thêm các Handler (Lệnh)
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("reset", reset_command))
    application.add_handler(CommandHandler("stats", stats_command))

    # Thêm Handler (Tin nhắn text thông thường)
    # Lọc TEXT và bỏ qua COMMAND (để không bị trùng)
    application.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message))

    # Chạy JobQueue: mỗi 30 phút (1800 giây) sẽ gọi hàm dọn dẹp các session hết hạn
    if application.job_queue:
        application.job_queue.run_repeating(cleanup_job, interval=1800, first=60)
        logger.info("⏱️  Đã kích hoạt JobQueue tự động dọn memory.")

    # Bắt đầu chạy bot cho đến khi nhấn Ctrl-C
    logger.info("✅ Bot đang lắng nghe tin nhắn...")
    application.run_polling()

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        logger.info("🛑 Đã tắt bot.")
    except Exception as e:
        logger.error(f"❌ Lỗi nghiêm trọng: {e}")
