"""
config.py - Quản lý cấu hình bot từ biến môi trường
"""
import os
from dotenv import load_dotenv

load_dotenv()


def _require(key: str) -> str:
    """Lấy biến môi trường bắt buộc, raise lỗi nếu thiếu."""
    val = os.getenv(key)
    if not val:
        raise ValueError(
            f"❌ Thiếu biến môi trường: {key}\n"
            f"   Hãy copy .env.example thành .env và điền giá trị vào."
        )
    return val


class Config:
    # Telegram
    TELEGRAM_BOT_TOKEN: str = _require("TELEGRAM_BOT_TOKEN")

    # Gemini
    GEMINI_API_KEY: str = _require("GEMINI_API_KEY")
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-flash-latest")

    # Bot behavior
    MAX_HISTORY: int = int(os.getenv("MAX_HISTORY", "20"))
    HISTORY_TTL: int = int(os.getenv("HISTORY_TTL", "3600"))
    BOT_PERSONA: str = os.getenv(
        "BOT_PERSONA",
        "Bạn là một trợ lý thông minh, thân thiện và hữu ích. "
        "Hãy trả lời bằng ngôn ngữ mà người dùng đang dùng. "
        "Ngắn gọn, rõ ràng và chính xác.",
    )


config = Config()
