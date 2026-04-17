"""
gemini_agent.py - Agent AI với bộ nhớ ngữ cảnh per-user

Mỗi user có một lịch sử hội thoại riêng biệt (conversation history).
Gemini sẽ dùng toàn bộ lịch sử đó để trả lời theo ngữ cảnh.
"""
import asyncio
import time
import logging
from typing import Optional

import google.generativeai as genai
from google.generativeai.types import HarmCategory, HarmBlockThreshold

from bot.config import config

logger = logging.getLogger(__name__)

# Cấu hình SDK Gemini
genai.configure(api_key=config.GEMINI_API_KEY)

# Safety settings - nới lỏng filter để bot không bị block quá nhiều
SAFETY_SETTINGS = {
    HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_ONLY_HIGH,
    HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_ONLY_HIGH,
    HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_ONLY_HIGH,
    HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_ONLY_HIGH,
}

# Generation config
GENERATION_CONFIG = genai.GenerationConfig(
    temperature=0.75,       # Sáng tạo vừa phải
    top_p=0.95,
    max_output_tokens=2048,
)


class ConversationSession:
    """Lưu lịch sử hội thoại + timestamp của một user."""

    def __init__(self):
        self.history: list[dict] = []   # [{role, parts}]
        self.last_active: float = time.time()

    def add_message(self, role: str, text: str) -> None:
        """Thêm tin nhắn vào lịch sử. role = 'user' | 'model'"""
        self.history.append({"role": role, "parts": [text]})
        self.last_active = time.time()
        # Giới hạn số lượng tin nhắn
        if len(self.history) > config.MAX_HISTORY * 2:
            # Xóa 2 tin cũ nhất (1 cặp user-model)
            self.history = self.history[2:]

    def is_expired(self) -> bool:
        return (time.time() - self.last_active) > config.HISTORY_TTL

    def reset(self) -> None:
        self.history = []
        self.last_active = time.time()


class GeminiAgent:
    """
    Agent Gemini với bộ nhớ ngữ cảnh per-user.
    Thread-safe với asyncio.Lock per user.
    """

    def __init__(self):
        self._model = genai.GenerativeModel(
            model_name=config.GEMINI_MODEL,
            system_instruction=config.BOT_PERSONA,
            safety_settings=SAFETY_SETTINGS,
            generation_config=GENERATION_CONFIG,
        )
        self._sessions: dict[int, ConversationSession] = {}  # user_id -> session
        self._locks: dict[int, asyncio.Lock] = {}            # user_id -> lock
        logger.info(f"✅ GeminiAgent khởi tạo với model: {config.GEMINI_MODEL}")

    def _get_session(self, user_id: int) -> ConversationSession:
        """Lấy hoặc tạo mới session cho user."""
        if user_id not in self._sessions:
            self._sessions[user_id] = ConversationSession()
        session = self._sessions[user_id]
        # Reset nếu hết hạn
        if session.is_expired():
            session.reset()
            logger.info(f"⏱️  Session của user {user_id} đã hết hạn, reset.")
        return session

    def _get_lock(self, user_id: int) -> asyncio.Lock:
        if user_id not in self._locks:
            self._locks[user_id] = asyncio.Lock()
        return self._locks[user_id]

    async def chat(self, user_id: int, user_message: str) -> str:
        """
        Gửi tin nhắn và nhận phản hồi từ Gemini.
        Tự động quản lý ngữ cảnh hội thoại.
        """
        async with self._get_lock(user_id):
            session = self._get_session(user_id)

            try:
                # Tạo chat session với lịch sử hiện tại
                chat = self._model.start_chat(history=session.history)

                # Gửi tin nhắn (chạy trong thread pool để không block event loop)
                loop = asyncio.get_event_loop()
                response = await loop.run_in_executor(
                    None,
                    lambda: chat.send_message(user_message)
                )

                reply = response.text.strip()

                # Lưu vào lịch sử
                session.add_message("user", user_message)
                session.add_message("model", reply)

                logger.info(
                    f"💬 User {user_id}: '{user_message[:50]}...' "
                    f"→ Bot: '{reply[:50]}...'"
                )
                return reply

            except Exception as e:
                logger.error(f"❌ Lỗi Gemini API cho user {user_id}: {e}")
                return (
                    "⚠️ Xin lỗi, tôi gặp sự cố khi xử lý yêu cầu của bạn. "
                    "Vui lòng thử lại sau."
                )

    def reset_context(self, user_id: int) -> None:
        """Xóa lịch sử hội thoại của user."""
        if user_id in self._sessions:
            self._sessions[user_id].reset()
        logger.info(f"🔄 Reset context của user {user_id}")

    def get_stats(self, user_id: int) -> dict:
        """Trả về thông tin thống kê session của user."""
        if user_id not in self._sessions:
            return {"messages": 0, "active": False}
        session = self._sessions[user_id]
        return {
            "messages": len(session.history),
            "last_active": session.last_active,
            "expired": session.is_expired(),
        }

    def cleanup_expired_sessions(self) -> int:
        """Dọn dẹp sessions đã hết hạn. Trả về số session đã xóa."""
        expired = [uid for uid, s in self._sessions.items() if s.is_expired()]
        for uid in expired:
            del self._sessions[uid]
            if uid in self._locks:
                del self._locks[uid]
        if expired:
            logger.info(f"🧹 Đã dọn dẹp {len(expired)} session hết hạn.")
        return len(expired)


# Singleton agent dùng chung toàn app
agent = GeminiAgent()
