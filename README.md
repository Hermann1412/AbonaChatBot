# Abona AI Bot

> A Python/FastAPI microservice that adds intelligent customer-support chat to the **Abona e-commerce platform**.  
> Designed to run standalone for development and testing, then integrate with the Abona Node.js backend via a single HTTP call.

---

## Features

| Feature | Description |
|---|---|
| 🧠 Intent detection | Keyword + regex engine with spaCy optional upgrade |
| 🛍 Product search | Browse by category, gift, budget, or free-text |
| 📦 Order lookup | Check status of any order by UUID |
| 🌏 Thai language | Keywords for shipping, returns, payment, gift in Thai |
| 💾 Conversation memory | Per-session state; admin handoff after 2 unknowns |
| 🗄️ Dual DB | SQLite (zero-setup dev) or MySQL (production) |
| 🔒 Read-only | Two-layer guard — DB user + code-level SQL inspection |
| 🎴 Product cards | Browser UI renders image cards with price and type badge |

---

## Quick Start

```bash
cd AI_chat_bot/bot
pip install -r requirements.txt
python -m spacy download en_core_web_sm   # optional but recommended
```

Then start the server:

```bat
# Windows
run.bat

# Mac / Linux
./run.sh
```

Server starts at **http://localhost:8000**. Open `index.html` in your browser to chat.

---

## How to Test — Three Levels

### Level 1 — Terminal (no server needed)

```bash
cd AI_chat_bot
python test_terminal.py
```

Interactive prompt. Each response prints the detected intent so you can see exactly how the bot reads your message.

### Level 2 — Swagger UI (tests the raw API)

Start the server, then open **http://localhost:8000/docs** — you get a full Swagger interface to call `/analyze` interactively.

```bash
# Or use curl:
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d "{\"message\": \"show me clothing under 1000\"}"
```

### Level 3 — Browser Chat UI

1. Start the server (`run.bat`).
2. Open `index.html` (double-click it).
3. Set **Img base** to `http://localhost:3000` (or wherever your Abona app serves product images) to load real photos.
4. Chat — the UI renders scrollable product cards, shows the detected intent label, and maintains a conversation ID across turns.

---

## What You Can Ask

### Product browsing
```
show me clothing
sports gear under ฿1000
@abona gift
birthday present for my mom
@abona best
recommend something
what's popular
@abona cheap kitchen stuff
```

### Order status
```
check order 01d85a8b-dea3-4a47-8c25-0257d3722b6c
where is my order?       ← bot will ask for the UUID
```

### Policy questions (instant answers, no DB)
```
what is your return policy?
do you deliver to Bangkok?
how long does shipping take?
how can I pay?
do you accept Visa?
```

### Thai language
```
สวัสดี           → greeting
ของขวัญ          → gift search
จัดส่งใช้เวลานานแค่ไหน  → shipping
คืนสินค้าได้ไหม         → returns
```

---

## Supported Intents

| Intent | Example | DB Query? |
|---|---|---|
| `greeting` | "hi", "สวัสดี" | No |
| `order_lookup` | "check order `<uuid>`" | Yes — orders table |
| `gift` | "birthday present", "surprise" | Yes — products |
| `budget` | "under ฿500", "cheap" | Yes — products |
| `best` | "recommend", "popular" | Yes — products |
| `category` | "show me clothing", "sports" | Yes — products by type |
| `product_search` | "I'm looking for...", "find X" | Yes — products |
| `shipping` | "do you deliver?", "track" | No |
| `returns` | "refund", "exchange" | No |
| `payment` | "Visa", "how to pay" | No |
| `handoff` | (after 2× unknown) | No — escalates to human |

---

## Project Structure

```
AI_chat_bot/
│
├── bot/                        Core Python microservice
│   ├── main.py                 FastAPI app — /analyze endpoint + session logic
│   ├── analyzer.py             Intent detection, budget/category/UUID extraction
│   ├── responder.py            Builds reply text from intent + product data
│   ├── db.py                   SQLite / MySQL data layer (read-only)
│   ├── intents.py              Keyword rules, policy replies, category map
│   ├── session.py              In-memory conversation state (30 min TTL)
│   ├── seed_db.py              Seeds SQLite with 15 sample products
│   ├── abona_test.db           SQLite dev database (auto-seeded)
│   ├── requirements.txt
│   ├── .env                    DB credentials (not committed)
│   └── .env.example            Template
│
├── tests/                      Automated pytest suite
│   ├── conftest.py             Adds bot/ to sys.path
│   ├── test_analyzer.py        Intent + entity extraction tests
│   ├── test_responder.py       Reply builder tests
│   └── test_api.py             Live FastAPI endpoint tests
│
├── scripts/                    One-time setup utilities
│   └── create_readonly_user.sql  Run once as MySQL root to provision aibot_readonly
│
├── index.html                  Browser chat UI — open via Live Server at http://127.0.0.1:5500/
│
├── docs/                       Documentation & assets
│   ├── report.html             Full technical report (open → Print → Save as PDF)
│   └── image.png               Screenshot
│
├── test_terminal.py            Interactive terminal tester (no server needed)
├── run.bat                     Start bot server — Windows
├── run.sh                      Start bot server — Mac/Linux
└── README.md
```

---

## Configuration

All settings live in `bot/.env`:

```env
BOT_PORT=8000

# Leave DB_HOST blank to use SQLite (zero-setup dev mode).
# Set DB_HOST to activate MySQL (production mode).
DB_HOST=localhost
DB_PORT=3306
DB_USER=aibot_readonly
DB_PASSWORD=your_password
DB_NAME=abona_shop

READONLY=true   # never disable this in production
```

### Switching from SQLite to MySQL

1. Run `bot/create_readonly_user.sql` once in MySQL Workbench (as root).
2. Set `DB_HOST` in `bot/.env` — the bot switches automatically on next start.
3. Run `python inspect_db.py` to verify the connection and schema.

---

## Read-Only Design

The bot **can never modify your data**. Two independent layers enforce this:

1. **Database layer** — `aibot_readonly` MySQL user has only `GRANT SELECT`. Any INSERT/UPDATE/DELETE is rejected by MySQL before reaching the application.
2. **Code layer** — `db._ensure_readonly()` inspects every SQL string before execution. Any forbidden keyword raises `WriteAttemptedError` instantly.

```python
# Test it manually:
from db import _ensure_readonly, WriteAttemptedError
_ensure_readonly("DELETE FROM products")   # → raises WriteAttemptedError
_ensure_readonly("SELECT * FROM products") # → passes silently
```

---

## Automated Tests

```bash
cd AI_chat_bot
pytest
```

Covers: intent detection, budget extraction, category detection, UUID extraction, reply formatting, empty-result handling, and the live FastAPI endpoint.

---

## Integration with Abona (Node.js)

When you're ready to connect this bot to the Abona website, only **two changes** are needed on the Node.js side:

**1. Add to `backend/.env`:**
```
BOT_URL=http://localhost:8000
```

**2. In `backend/routes/chat.js`, on every `customer:message` event:**
```javascript
// Immediate @abona response
if (message.includes('@abona')) {
  const { reply, products, intent } = await fetch(`${BOT_URL}/analyze`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message, conversation_id: conversationId }),
  }).then(r => r.json());
  socket.emit('bot:message', { reply, products, intent });
}

// 30-second admin-away auto-reply
const timer = setTimeout(async () => {
  const data = await fetch(`${BOT_URL}/analyze`, {
    method: 'POST',
    body: JSON.stringify({ message, force_auto_reply: true }),
  }).then(r => r.json());
  socket.emit('bot:message', data);
}, 30000);
```

The response shape `{ reply, products, intent, budget, conversation_id }` maps directly to what the Abona chat already expects — no frontend changes needed.

---

*Built by Hermann N'zi Ngenda — April 2026*  
*Part of the Abona e-commerce platform project*
