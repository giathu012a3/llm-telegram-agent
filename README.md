# Personal AI Assistant Agent (Trợ Lý Ảo Telegram Bot)

Dự án phát triển một AI Agent ứng dụng thực tế trên Telegram. Được xây dựng từ đầu bằng bộ framework `python-telegram-bot v20+` (hỗ trợ Async hoàn toàn) và tích hợp trực tiếp với API của **Google Gemini Flash** (Phiên bản mới nhất).

Dự án này là minh chứng rõ ràng cho việc phát triển một sản phẩm AI từ ý tưởng (idea) -> bản nguyên mẫu (prototype) -> ứng dụng (application) hoàn chỉnh, đặc biệt tập trung vào việc xử lý bộ nhớ ngữ cảnh và tự động hoá tác vụ bất đồng bộ.

## 🚀 Tính năng kỹ thuật nổi bật (Highlights)

1. **Quản lý ngữ cảnh thông minh (Per-User Context Memory):**
   - Thiết kế kiến trúc phân lập ngữ cảnh cho nhiều người dùng cùng lúc.
   - Bot tự động theo dõi và ghi nhớ lịch sử trò chuyện độc lập dựa trên `user_id`.
   - Ngăn chặn tuyệt đối tình trạng "râu ông nọ cắm cằm bà kia" hoặc rò rỉ dữ liệu (Prompt bleeding) khi có nhiều người cùng lúc nhắn tin cho API.

2. **Quản lý tài nguyên tự động (Automated TTL Cleanup):**
   - Ứng dụng kiến trúc `JobQueue` (Hàng đợi tác vụ) để định kỳ chạy background task dọn dẹp các phiên trò chuyện lỗi thời.
   - Mỗi bộ nhớ ngữ cảnh được cấp một biến số Time-To-Live (TTL). Nếu người dùng không tương tác trong một khoảng thời gian (VD: 1 giờ), dữ liệu bộ nhớ của họ sẽ được tự động giải phóng khỏi RAM để tối ưu hóa server.

3. **An toàn luồng & Bất đồng bộ (Thread-Safety & Async I/O):**
   - Hệ thống được viết 100% bằng cơ chế `async/await` hiện đại của Python.
   - Ứng dụng Khóa luồng (`asyncio.Lock()`) riêng biệt cho từng người dùng, ngăn chặn xung đột (Race conditions) khi người dùng spam tin nhắn liên tục.
   - Các tác vụ gọi API ra bên ngoài tới máy chủ Google được đóng gói vào ThreadPool, đảm bảo luồng ứng dụng chính của Telegram luôn chạy mượt mà mà không bị treo.

4. **Kết nối API linh hoạt (Gemini SDK Configuration):**
   - Tích hợp trực tiếp thư viện `google-generativeai`.
   - Cấu hình chỉ số sinh nội dung (Generation Configs) và Hệ thống tính cách (System Prompts/Persona) linh hoạt thông qua biến môi trường `.env`.

## 🛠 Cấu trúc dự án
```text
.
├── bot/
│   ├── __init__.py        
│   ├── config.py          # Script tải và xác thực biến môi trường
│   ├── gemini_agent.py    # Lõi xử lý AI Agent, Context Memory và Khóa luồng
│   └── handlers.py        # Controller điều hướng lệnh và tin nhắn của Telegram
├── .env.example           # File mẫu biến môi trường
├── requirements.txt       
└── main.py                # Điểm khởi chạy, khởi tạo Event Loop và JobQueue
```

## 💻 Tech Stack
- **Languages/Core:** Python 3.12, Asyncio
- **Frameworks:** `python-telegram-bot` (v21.6)
- **AI/LLM:** `google-generativeai` (Gemini API Flash Model)
- **Architecture:** Bất đồng bộ, Event-Driven

## ⚙️ Hướng dẫn cài đặt & chạy thử nghiệm

### 1. Yêu cầu hệ thống
- Python 3.12 trở lên.

### 2. Cài đặt thư viện
Tại thư mục gốc, tạo môi trường ảo và cài đặt các dependencies:
```powershell
# Tạo môi trường ảo
python -m venv .venv
.\.venv\Scripts\activate

# Cài đặt
pip install -r requirements.txt
```

### 3. Biến môi trường
Copy file `.env.example` thành `.env` và điền thông tin sau:
```bash
cp .env.example .env
```
- `TELEGRAM_BOT_TOKEN`: Lấy từ @BotFather trên Telegram.
- `GEMINI_API_KEY`: Lấy miễn phí tại Google AI Studio.

### 4. Khởi chạy 
Chạy file python gốc:
```powershell
python main.py
```
Mở Telegram và gửi lệnh `/start` cho con bot để bắt đầu test thử ứng dụng!
