# Personal AI Assistant Agent (Telegram Bot Integration)

A robust, asynchronous AI-powered Telegram Bot serving as a personal LLM agent. Built from scratch with `python-telegram-bot v20+` and integrated directly with Google's state-of-the-art **Gemini Flash API**. 

This project demonstrates practical AI product development from idea to prototype, focusing on context memory automation and asynchronous user handling.

## 🚀 Key Technical Features

1. **Per-User Context Memory Management:**
   - Designed a multi-user context isolation architecture.
   - The bot accurately maintains individual conversation histories per structural `user_id`.
   - Prevents prompt bleeding/data cross-contamination between concurrent users interacting with the bot.

2. **Automated Resource Management (TTL Cleanup):**
   - Implemented a custom `JobQueue` architecture to periodically flush inactive sessions.
   - Sessions are marked with a Time-To-Live (TTL) integer. If a user is inactive for a specific timeframe (e.g., 1 hour), their context array is pruned from RAM automatically.
   
3. **Thread-Safety & Asynchronous I/O:**
   - 100% Async functionality using modern Python `async/await`. 
   - Utilizes `asyncio.Lock` per user to ensure safe concurrent API requests, preventing race conditions when users spam the bot with rapid successive messages.
   - External LLM API calls are executed inside thread pools to keep the Telegram event loop completely non-blocking.

4. **Dynamic LLM Configuration (Gemini API):**
   - Direct integration via the newly updated `google-generativeai`.
   - Tuned generation configs with adjustable Persona configurations via `.env` variables.
   - Automatically adapts prompts and history parsing to match the specific model endpoints.

## 🛠 Project Architecture
```text
.
├── bot/
│   ├── __init__.py        
│   ├── config.py          # Environment validation & loading
│   ├── gemini_agent.py    # Core Agent logic, Context Memory, Thread Locks
│   └── handlers.py        # Telegram router (Commands, Conversational filters)
├── .env.example           # Environment template (API keys, settings)
├── requirements.txt       
└── main.py                # Entry point, Event Loop & JobQueue Initialization
```

## 💻 Tech Stack
- **Languages/Core:** Python 3.12, Asyncio
- **Frameworks:** `python-telegram-bot` (v21.6)
- **AI/LLM:** `google-generativeai` (Gemini API Flash Model)
- **Design Patterns:** Singleton (AI Agent Engine), Event-Driven Handlers, Observer.

## ⚙️ How to run locally

### 1. Prerequisites
- Python 3.12+

### 2. Installation
```powershell
# Create Virtual Environment 
python -m venv .venv
.\.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Environment Variables
Copy `.env.example` to `.env` and fill in your tokens:
```bash
cp .env.example .env
```
- `TELEGRAM_BOT_TOKEN`: From Telegram @BotFather.
- `GEMINI_API_KEY`: From Google AI Studio.

### 4. Run the Bot
```powershell
python main.py
```
Send `/start` to your bot via Telegram to initiate a session!
