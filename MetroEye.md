# MetroEye — ClaudeCode Instructions

## Project overview

MetroEye is an AI agent that monitors passenger occupancy at Metrolínea bus stops (Bucaramanga, Colombia) using computer vision. When a stop exceeds its capacity threshold, an agent decides the best operational action and notifies the operator and user.

**Hackathon context:** 5-hour build. Focus on a working demo, not production-ready code. Prioritize clarity and visual impact for the pitch.

---

## System flow

```
[Video/Frame] → [Moondream3 person counter] → [FiftyOne annotated view]
                                                      ↓
                                          [Threshold comparator]
                                                      ↓
                                          [Google ADK agent decides]
                                         ↙           ↓           ↘
                              [Operator alert]  [Action suggestion]  [User notification]
```

---

## Stack

- **Vision:** `moondream` (local, fast) or `Qwen3-VL` via API for person counting
- **Visualization:** `fiftyone` for annotated frame display
- **Agent:** `google-adk` (Google Agent Development Kit)
- **Notifications:** Console + optional Twilio SMS simulation
- **Runtime:** Python 3.11+, async where needed

---

## What to build (priority order)

### 1. `vision/counter.py` — Person counter
- Accepts a video path or image path
- Uses Moondream3 to count people waiting at a stop
- Returns: `{"route": str, "stop": str, "count": int, "threshold": int, "timestamp": str}`
- Must work with both static images and video frames
- Include a `simulate_frame()` function for demo mode (uses sample images from `data/samples/`)

### 2. `vision/annotator.py` — FiftyOne integration
- Takes the frame + count result
- Adds bounding box annotations and occupancy label to the frame
- Launches FiftyOne app to display the annotated frame
- Add a field `occupancy_status`: `"normal"` | `"warning"` | `"critical"`

### 3. `agent/decision_agent.py` — Google ADK agent
- Receives the occupancy event: `{"route", "count", "threshold", "stop"}`
- System prompt: expert Metrolínea operations coordinator
- Decides between:
  - `"reduce_interval"`: request next bus to come sooner
  - `"add_auxiliary"`: dispatch an auxiliary bus on this route
  - `"reroute_users"`: suggest users take an alternative route
- Returns structured decision: `{"action": str, "reason": str, "urgency": "low"|"medium"|"high"}`

### 4. `notify/alert_handler.py` — Notification dispatcher
- Takes the agent decision and sends:
  - **Operator alert:** formatted log/print with color (use `colorama`) simulating a control center notification
  - **User notification:** formatted message simulating WhatsApp (print to console with clear formatting)
- Include `format_operator_message()` and `format_user_message()` functions

### 5. `dashboard/app.py` — Simple status dashboard
- A minimal terminal dashboard using `rich` library
- Shows: current stop, count vs threshold, occupancy %, agent decision, timestamp
- Updates every 5 seconds in demo mode

### 6. `main.py` — Orchestrator
- Runs the full pipeline end-to-end
- Accepts CLI args: `--video`, `--image`, `--demo` (uses sample data)
- `--demo` mode loops through `data/samples/` images sequentially
- Prints a clear separator between each pipeline run

---

## Environment variables (`.env`)

```
MOONDREAM_API_KEY=        # optional if using API, not needed for local
GOOGLE_API_KEY=           # for Google ADK / Gemini
TWILIO_ACCOUNT_SID=       # optional, for real SMS
TWILIO_AUTH_TOKEN=        # optional
TWILIO_FROM=              # optional
OPERATOR_PHONE=           # optional
```

---

## Route configuration (`utils/routes.py`)

Hardcode realistic Metrolínea routes for Bucaramanga:

```python
ROUTES = {
    "P10": {"name": "Palenque - Centro", "capacity": 40, "frequency_min": 8},
    "RD15": {"name": "Real de Minas - Cabecera", "capacity": 45, "frequency_min": 10},
    "M30": {"name": "Morrorico - Lagos", "capacity": 38, "frequency_min": 12},
    "T5":  {"name": "Terminal - UIS", "capacity": 50, "frequency_min": 6},
}
OVERFLOW_THRESHOLD = 0.85  # 85% capacity triggers warning
CRITICAL_THRESHOLD = 1.0   # 100% triggers critical alert
```

---

## Sample data (`data/samples/`)

Download or include 3–5 images of crowded bus stops. For demo purposes, create a `data/generate_samples.py` script that:
- Downloads 3 free-use images of bus stops from Unsplash or uses placeholder images
- Falls back to generating synthetic frame metadata if images unavailable

---

## Key implementation notes

1. **Moondream prompt for counting:** Use `"How many people are waiting at this bus stop? Answer with just a number."` — it's reliable for crowd counting.

2. **ADK agent:** Keep the system prompt focused. Give it the route context and capacity data. It should reason briefly before deciding.

3. **FiftyOne:** Launch with `fo.launch_app(dataset)` — this opens a browser tab. For the demo, this is the visual centerpiece. Make sure annotations are visible.

4. **Error handling:** Wrap the vision step in try/except. If Moondream fails, fall back to a random count between 30–55 for demo continuity.

5. **Demo flow for pitch:** Run `python main.py --demo` and walk through 3 scenarios:
   - Normal occupancy (count < threshold)
   - Warning (count near threshold)
   - Critical (count > threshold → agent fires → notifications show)

---

## File structure

```
metroeye/
├── CLAUDE.md               ← this file
├── README.md
├── requirements.txt
├── .env.example
├── main.py                 ← CLI entrypoint
├── data/
│   ├── samples/            ← bus stop images for demo
│   └── generate_samples.py
├── vision/
│   ├── __init__.py
│   ├── counter.py          ← Moondream person counter
│   └── annotator.py        ← FiftyOne annotator
├── agent/
│   ├── __init__.py
│   ├── decision_agent.py   ← Google ADK agent
│   └── prompts.py          ← system + user prompt templates
├── notify/
│   ├── __init__.py
│   └── alert_handler.py    ← operator + user notifications
├── dashboard/
│   ├── __init__.py
│   └── app.py              ← rich terminal dashboard
└── utils/
    ├── __init__.py
    ├── routes.py            ← Metrolínea route config
    └── logger.py            ← shared logging setup
```

---

## Running the project

```bash
# Install dependencies
pip install -r requirements.txt

# Copy and fill env
cp .env.example .env

# Run demo mode (no camera needed)
python main.py --demo

# Run with a specific image
python main.py --image data/samples/stop_01.jpg --route P10

# Run with video
python main.py --video data/bus_stop.mp4 --route RD15
```

---

## Pitch demo script (3 minutes)

1. Show the FiftyOne annotated frame — "this is the computer vision layer counting passengers in real time"
2. Trigger a critical scenario — "the stop hits 110% capacity"
3. Show the agent decision in terminal — "the AI agent decides to dispatch an auxiliary bus"
4. Show the operator + user notification — "the control center gets alerted, the user gets a message"
5. Point to the dashboard — "operators see this live"

---

## Out of scope (do not build)

- Real GPS integration
- Actual WhatsApp API (Twilio is optional, console print is enough)
- Authentication / user accounts
- Database persistence
- Docker / deployment config
