# WhatsApp AI Agent

A WhatsApp client agent powered by Claude AI, with a live admin dashboard.

## Stack
- **Backend**: Python + FastAPI
- **AI**: Claude (`claude-sonnet-4-6`) via Anthropic SDK
- **WhatsApp**: Meta Cloud API (webhooks)
- **Storage**: SQLite
- **Frontend**: HTML + Tailwind CSS

## Project Structure
```
├── backend/
│   ├── main.py        # FastAPI app + webhook endpoints
│   ├── agent.py       # Claude AI logic
│   ├── whatsapp.py    # WhatsApp Cloud API client
│   ├── database.py    # SQLite conversation storage
│   └── config.py      # Environment variables
├── frontend/
│   ├── index.html     # Admin dashboard
│   └── app.js         # Dashboard JS
├── .env.example
└── requirements.txt
```

## Setup

### 1. Clone & install
```bash
git clone https://github.com/keljinchua-coder/Test-Agent.git
cd Test-Agent
python -m venv venv
# Windows: venv\Scripts\activate  |  Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure environment
```bash
cp .env.example .env
# Fill in your keys in .env
```

Required keys:
| Key | Where to get it |
|-----|----------------|
| `ANTHROPIC_API_KEY` | [console.anthropic.com](https://console.anthropic.com) |
| `WHATSAPP_TOKEN` | Meta Developer App → WhatsApp → API Setup |
| `PHONE_NUMBER_ID` | Meta Developer App → WhatsApp → API Setup |
| `WEBHOOK_VERIFY_TOKEN` | Any string you choose (used to verify the webhook) |

### 3. Run the server
```bash
uvicorn backend.main:app --reload --port 8000
```

Dashboard: [http://localhost:8000](http://localhost:8000)

### 4. Expose webhook (local dev)
```bash
ngrok http 8000
```
Copy the `https://xxx.ngrok.io/webhook` URL into your Meta App → WhatsApp → Configuration → Webhook URL.
Set the **Verify Token** to match `WEBHOOK_VERIFY_TOKEN` in your `.env`.

## Dashboard Features
- Live conversation list (auto-refreshes every 5s)
- Full chat thread view (auto-refreshes every 3s)
- Manual message override per contact
- Pause / Resume AI per contact
- Contact search

## How it works
1. Client sends a WhatsApp message
2. Meta delivers it to your `/webhook` endpoint
3. The message is saved and passed to Claude with conversation history
4. Claude's reply is saved and sent back via WhatsApp API
5. Dashboard reflects everything in real time
