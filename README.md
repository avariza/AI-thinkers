# 🔌 AI Ops Circuit Breaker

**A production-ready multi-agent system for building reliable AI applications**

Built for **AI Tinkerers Montreal Demo Night** - November 20, 2025 🍁

---

## 🎯 What Is This?

This is a **live demonstration** of production AI reliability patterns, featuring:

- ⚡ **Multi-Agent System** - Router, Health Monitor, and Fallback agents working together
- 🔄 **Circuit Breaker Pattern** - Automatic failure detection and recovery
- 🛡️ **Hallucination Detection** - Real-time validation of AI responses
- 📊 **Live Metrics Dashboard** - Monitor system health in real-time
- 🚀 **Graceful Degradation** - Fallback to secondary models when primary fails

### How It Works

```mermaid
graph LR
    A[👤 Request] --> B[Router Agent]
    B --> C[Health Monitor Agent<br/>Primary Model]
    C --> D[Hallucination<br/>Detector]
    D -->|✅ Valid| E[Response]
    D -.->|❌ Issue Detected| F[Fallback Agent<br/>Backup Model]
    F --> E
    
    style B fill:#6366f1,color:#fff,stroke:#4f46e5,stroke-width:3px
    style C fill:#06b6d4,color:#fff,stroke:#0891b2,stroke-width:3px
    style D fill:#f59e0b,color:#fff,stroke:#d97706,stroke-width:3px
    style F fill:#ef4444,color:#fff,stroke:#dc2626,stroke-width:3px
    style E fill:#22c55e,color:#fff,stroke:#16a34a,stroke-width:2px
```

**Simple:** Detect hallucinations → Fail over to lighter model → Keep serving ✅

### The Problem This Solves

When you deploy AI models to production, they **fail**:
- Models hallucinate incorrect information
- APIs timeout or go down
- Quality degrades unpredictably

This system demonstrates how to build **99%+ uptime** AI applications using proven reliability patterns from distributed systems.

---

## 🏗️ Architecture

```
User Request
    ↓
┌─────────────────┐
│  Router Agent   │ ← Orchestrates the request
└────────┬────────┘
         ↓
┌─────────────────┐
│ Health Monitor  │ ← Calls primary model
└────────┬────────┘
         ↓
┌─────────────────┐
│ Hallucination   │ ← Validates response quality
│   Detector      │
└────────┬────────┘
         ↓
    [Is Valid?] ──No──→ ┌──────────────┐
         │              │ Fallback     │
         Yes            │ Agent        │
         ↓              └──────────────┘
    Response                  ↓
                         Backup Model
```

### Components

1. **Router Agent** (`agents/router_agent.py`)
   - Orchestrates all requests
   - Coordinates between agents
   - Aggregates logs and metrics

2. **Health Monitor Agent** (`agents/health_monitor_agent.py`)
   - Calls primary AI model (Gemini 1.5 Flash - configured for hallucination demo)
   - Monitors response quality and latency
   - Reports health status

3. **Hallucination Detector** (`core/hallucination_detector.py`)
   - Analyzes responses for hallucinations using:
     - Confidence scoring
     - Consistency checks
     - Uncertainty marker detection
   - Returns detailed scores and reasoning

4. **Fallback Agent** (`agents/fallback_agent.py`)
   - Provides backup responses using better model (Gemini 1.5 Pro)
   - Activates when primary model fails
   - Ensures service continuity

5. **Circuit Breaker** (`core/circuit_breaker.py`)
   - Implements the Circuit Breaker pattern
   - Three states: CLOSED (normal), OPEN (failing), HALF_OPEN (testing)
   - Automatically switches between primary and fallback models

---

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- [uv](https://docs.astral.sh/uv/) - Fast Python package installer
- Gemini API key (free tier: https://aistudio.google.com/app/apikey)

### Installation

1. **Install uv** (if not already installed)
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

2. **Navigate to the project**
```bash
cd AI-thinkers
```

3. **Run the setup script** (recommended)
```bash
chmod +x scripts/setup.sh
./scripts/setup.sh
```

Or manually:

```bash
# Create virtual environment
uv venv

# Activate virtual environment
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
uv pip install -e .
```

4. **Configure API key**
```bash
# Create .env file
cp env_template.txt .env

# Edit .env and add your Gemini API key
# GEMINI_API_KEY=your_api_key_here
```

5. **Run the application**
```bash
python app.py
```

6. **Open your browser**
```
http://localhost:8000
```

---

## 🎮 Usage

### Web Dashboard

The web interface provides:

- **Circuit Breaker Status** - Real-time state monitoring
- **System Metrics** - Requests, hallucinations, fallbacks, latency, uptime
- **Test Interface** - Send custom prompts
- **Agent Logs** - Live stream of agent activities
- **Architecture Diagram** - Visual system overview

### Try It Out

1. **Normal Request**: Enter a regular prompt and see the system work
2. **Trigger Hallucination**: Click the "Trigger Hallucination" button to test detection (7 different prompts including fake telescopes, impossible facts, and fabricated academic sources)
3. **Circuit Breaker**: First failure immediately opens circuit (demo mode - configured for instant response)
4. **Fallback Mode**: Send requests while circuit is open to see graceful degradation to backup model
5. **Half-Open Recovery**: After 10 seconds, circuit automatically tests if primary model recovered
6. **Reset**: Use "Reset Circuit" to restore normal operation and clear all metrics

### API Endpoints

- `POST /api/process` - Process a request through the agent system
- `GET /api/metrics` - Get current circuit breaker metrics
- `POST /api/reset` - Reset the circuit breaker
- `GET /health` - Health check endpoint
- `WS /ws` - WebSocket for real-time updates

### Testing the Circuit Breaker

**Automated Testing:**
```bash
# Run full test suite (includes 30s wait)
./scripts/test_circuit.sh

# Or use Python script
python scripts/test_circuit.py                # Full test
python scripts/test_circuit.py --quick        # Skip timeout wait
python scripts/test_circuit.py --interactive  # Interactive mode
```

**Manual Testing:**
See `scripts/QUICK_TESTS.md` for quick curl commands or `scripts/CIRCUIT_BREAKER_TESTS.md` for comprehensive testing guide.

---

## 🔧 Configuration

Edit `config.py` or set environment variables:

```python
# Circuit Breaker Settings
# DEMO MODE: Immediate circuit open for live demonstration
failure_threshold = 1      # Failures before opening (DEMO: 1, PROD: 3-5)
success_threshold = 2      # Successes to close circuit
timeout_seconds = 10       # Time before trying half-open (DEMO: 10s, PROD: 60-300s)

# Hallucination Detection
confidence_threshold = 0.6 # Below this = hallucination

# Model Configuration (read from environment variables)
primary_model = "gemini-1.5-flash"   # Use Flash for more hallucinations (demo)
fallback_model = "gemini-1.5-pro"    # Use Pro for reliable fallback
```

---

## 📁 Project Structure

```
AI-thinkers/
├── app.py                      # FastAPI main application
├── config.py                   # Configuration settings
├── pyproject.toml              # Project config & dependencies (uv)
├── env_template.txt            # Environment template
├── README.md                   # This file
│
├── agents/                     # Agent implementations
│   ├── __init__.py
│   ├── router_agent.py         # Orchestration agent
│   ├── health_monitor_agent.py # Primary model agent
│   └── fallback_agent.py       # Backup model agent
│
├── core/                       # Core system components
│   ├── __init__.py
│   ├── circuit_breaker.py      # Circuit breaker pattern
│   ├── hallucination_detector.py # Detection engine
│   └── models.py               # Data models
│
├── scripts/                    # Scripts and documentation
│   ├── setup.sh                # Automated setup with uv
│   ├── test_circuit.sh         # ⚡ Bash test script (automated)
│   ├── test_circuit.py         # ⚡ Python test script (automated)
│   ├── CIRCUIT_BREAKER_TESTS.md # 📖 Comprehensive testing guide
│   ├── QUICK_TESTS.md          # 📖 Quick test reference
│   ├── DEMO_SCRIPT.md          # 🎤 5-minute demo guide
│   ├── QUICK_START.md          # 🚀 Quick start guide
│   ├── PRESENTATION_TIPS.md    # 🎯 Presentation tips
│   ├── PROJECT_SUMMARY.md      # 📋 Project summary
│   └── TESTING_SUMMARY.md      # ✅ Testing summary
│
└── static/                     # Web interface
    ├── index.html              # Dashboard UI
    ├── style.css               # Styling
    └── app.js                  # Frontend logic
```

---

## 🎯 Key Concepts

### Circuit Breaker Pattern

The circuit breaker prevents cascading failures by transitioning between three states:

#### 1. **CLOSED State** (Normal Operation)

```mermaid
graph LR
    A[User Request] --> B[Router Agent]
    B --> C{Circuit<br/>CLOSED}
    C --> D[Health Monitor]
    D --> E[Primary Model<br/>gemini-1.5-flash]
    E --> F[Hallucination<br/>Detector]
    F --> G{Valid<br/>Response?}
    G -->|Yes| H[Return Response]
    G -.->|No - Hallucination| I[Fallback Agent]
    E -.->|API Failure| I
    I --> J[Fallback Model<br/>gemini-1.5-pro]
    J --> K[Return Response]
    
    I -.->|Record Failure| L[Failure Counter++]
    L -.->|Count >= 1| M[Open Circuit]
    
    style B fill:#6366f1,color:#fff,stroke:#4f46e5,stroke-width:4px,font-size:16px
    style D fill:#06b6d4,color:#fff,stroke:#0891b2,stroke-width:4px,font-size:16px
    style F fill:#f59e0b,color:#fff,stroke:#d97706,stroke-width:4px,font-size:16px
    style I fill:#ef4444,color:#fff,stroke:#dc2626,stroke-width:4px,font-size:16px
    style C fill:#10b981,color:#fff,stroke:#059669,stroke-width:3px
    style E fill:#3b82f6,color:#fff,stroke:#2563eb,stroke-width:2px
    style J fill:#ec4899,color:#fff,stroke:#db2777,stroke-width:2px
    style H fill:#22c55e,color:#fff,stroke:#16a34a,stroke-width:2px
    style K fill:#22c55e,color:#fff,stroke:#16a34a,stroke-width:2px
    style M fill:#ef4444,color:#fff,stroke:#dc2626,stroke-width:2px
```

**Flow:** Request → Primary Model → Validation → Response  
**Failure Path:** Error/Hallucination → Fallback → Increment Counter → May Open Circuit

---

#### 2. **OPEN State** (Primary Model Failing)

```mermaid
graph LR
    A[User Request] --> B[Router Agent]
    B --> C{Circuit<br/>OPEN}
    C --> D[❌ Skip Primary]
    C --> E[Fallback Agent]
    E --> F[Fallback Model<br/>gemini-1.5-pro]
    F --> G[Hallucination<br/>Detector]
    G --> H[Return Response]
    
    D -.->|Primary Bypassed| I[Health Monitor<br/>Inactive]
    
    J[Timer: 10s] -.->|Timeout Elapsed| K{Attempt<br/>Recovery?}
    K -.->|Yes| L[Transition to<br/>HALF_OPEN]
    L -.->|Next Request| M[Test Primary Model]
    
    style B fill:#6366f1,color:#fff,stroke:#4f46e5,stroke-width:4px,font-size:16px
    style E fill:#ef4444,color:#fff,stroke:#dc2626,stroke-width:4px,font-size:16px
    style G fill:#f59e0b,color:#fff,stroke:#d97706,stroke-width:4px,font-size:16px
    style I fill:#6b7280,color:#fff,stroke:#4b5563,stroke-width:4px,font-size:16px
    style C fill:#ef4444,color:#fff,stroke:#dc2626,stroke-width:3px
    style D fill:#fca5a5,color:#000,stroke:#dc2626,stroke-width:2px
    style F fill:#ec4899,color:#fff,stroke:#db2777,stroke-width:2px
    style H fill:#22c55e,color:#fff,stroke:#16a34a,stroke-width:2px
    style L fill:#f59e0b,color:#fff,stroke:#d97706,stroke-width:2px
```

**Flow:** Request → Skip Primary → Fallback Model → Response  
**Recovery Path:** Timeout Timer → Auto-Transition → HALF_OPEN State

---

#### 3. **HALF_OPEN State** (Testing Recovery)

```mermaid
graph LR
    A[User Request] --> B[Router Agent]
    B --> C{Circuit<br/>HALF_OPEN}
    C --> D[Health Monitor<br/>Testing Primary]
    D --> E[Primary Model<br/>gemini-1.5-flash]
    E --> F{Request<br/>Success?}
    
    F -->|Yes| G[Success Counter++]
    G --> H{Count >= 2?}
    H -->|Yes| I[✓ Close Circuit<br/>CLOSED]
    H -->|No| J[Continue Testing]
    J -.->|Next Request| C
    
    F -.->|No - Failed| K[❌ Reset Counter]
    K -.->|Reopen| L[Circuit → OPEN]
    L -.->|Back to Fallback| M[Fallback Mode]
    
    I -.->|Restored| N[Normal Operations<br/>Resume]
    
    style B fill:#6366f1,color:#fff,stroke:#4f46e5,stroke-width:4px,font-size:16px
    style D fill:#06b6d4,color:#fff,stroke:#0891b2,stroke-width:4px,font-size:16px
    style C fill:#f59e0b,color:#fff,stroke:#d97706,stroke-width:3px
    style E fill:#3b82f6,color:#fff,stroke:#2563eb,stroke-width:2px
    style I fill:#10b981,color:#fff,stroke:#059669,stroke-width:3px
    style L fill:#ef4444,color:#fff,stroke:#dc2626,stroke-width:3px
    style N fill:#22c55e,color:#fff,stroke:#16a34a,stroke-width:2px
    style M fill:#ef4444,color:#fff,stroke:#dc2626,stroke-width:2px
```

**Flow:** Request → Test Primary → Count Successes → Close or Reopen  
**Success Path:** 2 consecutive successes → CLOSED (Normal Operations)  
**Failure Path:** Any failure → Reset Counter → OPEN (Back to Fallback)

### Hallucination Detection

The system detects hallucinations using multiple advanced techniques:

- **Confidence Scoring** - Model confidence + response quality analysis
- **Consistency Checks** - Internal contradictions, impossible facts
- **Temporal Logic** - Detects future events presented as past (e.g., "launched in 2025")
- **Fabrication Patterns** - Identifies fake academic sources, made-up statistics, invented entities
- **Uncertainty Markers** - Hedge words, vague language indicators
- **Format Validation** - Structure and relevance checks

### Multi-Agent Architecture

Benefits:
- **Separation of Concerns** - Each agent has one job
- **Easier Testing** - Test agents independently
- **Better Observability** - Clear logs from each component
- **Scalability** - Add new agents without changing existing ones

---

## 🛠️ Tech Stack

- **Backend**: FastAPI (Python)
- **AI Models**: Google Gemini (1.5 Pro + Flash)
- **Real-time**: WebSockets
- **Frontend**: Vanilla JavaScript (no frameworks)
- **Styling**: CSS3 with modern design
- **Package Manager**: uv (fast, modern Python package installer)

### Why These Choices?

- **FastAPI**: Async support, type hints, automatic docs
- **Gemini**: Free tier, excellent API, multimodal capabilities
- **Vanilla JS**: No build step, easy to understand and modify
- **Python**: Most popular language for AI/ML work
- **uv**: 10-100x faster than pip, better dependency resolution

---

## 📊 Performance

Typical metrics after running several requests:

- **Latency Overhead**: ~50-100ms for hallucination detection
- **Fallback Speed**: 2-3x faster than primary (lighter model)
- **Circuit Recovery**: Automatic after 30 seconds
- **Uptime**: 99%+ with fallback enabled

---

## 🚨 Troubleshooting

### "ModuleNotFoundError"
```bash
# Make sure you're in the virtual environment
source .venv/bin/activate
uv pip install -e .
```

### "API Key Not Found"
```bash
# Check your .env file
cat .env

# Make sure it contains:
# GEMINI_API_KEY=your_actual_key
```

### "Port 8000 already in use"
```bash
# Change the port in app.py:
uvicorn.run("app:app", host="0.0.0.0", port=8001)
```

### "Cannot connect to WebSocket"
- Check firewall settings
- Try using `localhost:8000` instead of `0.0.0.0:8000`
- Disable browser extensions that block WebSockets

---

## 🎓 Learning Resources

### Circuit Breaker Pattern
- [Martin Fowler - Circuit Breaker](https://martinfowler.com/bliki/CircuitBreaker.html)
- [Microsoft - Circuit Breaker Pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/circuit-breaker)

### AI Reliability
- [Design Patterns and Best Practices for Callbacks](https://google.github.io/adk-docs/callbacks/design-patterns-and-best-practices/)
- [OpenAI - Safety Best Practices](https://platform.openai.com/docs/guides/safety-best-practices)
- [Anthropic - Claude Safety](https://www.anthropic.com/index/claude-2)

### Multi-Agent Systems
- [Google ADK](https://google.github.io/adk-docs/agents/multi-agents/)
- [LangChain - Agents](https://python.langchain.com/docs/modules/agents/)


---

## 🤝 Contributing

This is a demo project, but feel free to:

- Fork and extend it
- Add new agents (e.g., logging agent, metrics agent)
- Integrate different models (GPT-4, Claude, Llama)
- Improve hallucination detection algorithms
- Add more sophisticated circuit breaker logic

---

## 📝 License

MIT License - Feel free to use this in your own projects!

---

## 👤 Author

**Angie Ariza**
- AI Lead Developer
- AI Tinkerers Montreal - November 20, 2025

---

## 🙏 Acknowledgments

- AI Tinkerers Montreal community
- All the AI builders pushing reliability forward

---

## 📬 Questions?

Feel free to reach out after the demo or open an issue on GitHub!

**Happy Building and please have some fun! 🚀**

