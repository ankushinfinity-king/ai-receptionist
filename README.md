# Mistral Voice Business Agent

## Problem Statement

Sales and support teams waste countless hours manually qualifying leads, estimating deal values, and scheduling follow-ups from voice conversations. This real-time voice AI agent automates the entire workflow: capturing customer intent, executing business logic functions, and outputting structured data for CRM integration while maintaining a natural conversational experience.

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Voice Input                               │
│                    (User Microphone)                             │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    LiveKit Server                               │
│              (WebRTC Real-time Transport)                        │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                Python Agent (main.py)                             │
│    ┌─────────────┐  ┌─────────────┐  ┌─────────────┐          │
│    │  Deepgram   │  │   Mistral   │  │   Cartesia  │          │
│    │    STT      │→ │     LLM     │→ │    TTS      │          │
│    └─────────────┘  └─────────────┘  └─────────────┘          │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│              Business Functions (agent_functions.py)            │
│                                                                  │
│  ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐     │
│  │ classify_lead  │ │ estimate_revenue│ │ schedule_followup│    │
│  │   (intent)     │ │(intent, urgency)│ │   (urgency)      │    │
│  └─────────────────┘ └─────────────────┘ └─────────────────┘     │
└─────────────────────────────────────────────────────────────────┘
                              │
              ┌───────────────┴───────────────┐
              │                               │
              ▼                               ▼
┌─────────────────────────────┐ ┌─────────────────────────────┐
│   Console/Logger Output      │ │    Voice Response            │
│   (Structured JSON)          │ │    (Natural Speech)          │
└─────────────────────────────┘ └─────────────────────────────┘
```

## Example Interaction

**User:** "Hi, I'm Sarah from TechCorp. We're looking to upgrade our entire team's software licenses ASAP—about 50 seats. Can we get a demo this week?"

**Agent (voice):** "Thank you, Sarah. I've noted your urgent need for 50 licenses at TechCorp. I'll schedule a demo within two hours and have our team reach out immediately."

**Console Output:**
```json
{
  "customer_name": "Sarah",
  "intent": "Upgrade software licenses for 50-seat team deployment",
  "urgency": "high",
  "lead_score": 9,
  "estimated_revenue": 100000,
  "recommended_action": "within 2 hours"
}
```

## Setup & Execution

### Prerequisites

- Python 3.11+
- LiveKit Cloud account (https://livekit.io)
- Mistral AI API key (https://console.mistral.ai)
- Deepgram API key (for STT)
- Cartesia API key (for TTS)

### Installation

```bash
git clone <repository>
cd mistral_voice_business_agent
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Configuration

```bash
cp .env.example .env
# Edit .env with your actual API keys
```

Required environment variables in `.env`:

| Variable | Description |
|----------|-------------|
| `LIVEKIT_URL` | WebSocket URL from LiveKit Cloud |
| `LIVEKIT_API_KEY` | API key from LiveKit Cloud |
| `LIVEKIT_API_SECRET` | API secret from LiveKit Cloud |
| `MISTRAL_API_KEY` | API key from Mistral Console |

Optional:
| `STT_PROVIDER` | Speech-to-text provider (default: deepgram) |
| `TTS_PROVIDER` | Text-to-speech provider (default: cartesia) |

### Running the Agent

```bash
python main.py start
```

The agent connects to your LiveKit room and waits for voice participants.

## Project Structure

```
mistral_voice_business_agent/
├── .env.example          # Environment variable template
├── requirements.txt      # Python dependencies
├── README.md            # Documentation
├── main.py              # LiveKit agent entrypoint
├── agent_functions.py   # Business logic tools
└── config.py            # Configuration loader
```

## JSON Output Schema

All conversations produce structured JSON logged to console:

```json
{
  "customer_name": "string",
  "intent": "string",
  "urgency": "string (high/medium/low)",
  "lead_score": "integer (1-10)",
  "estimated_revenue": "integer (USD)",
  "recommended_action": "string"
}
```

This output can be piped to CRM systems, analytics pipelines, or databases for automated lead tracking.
