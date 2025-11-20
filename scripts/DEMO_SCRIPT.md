# 🎯 AI Ops Circuit Breaker - 5 Minute Demo Script

**AI Tinkerers Montreal Demo Night - November 20, 2025**

---

## ⏱️ Timing Breakdown (5 minutes total)

- **0:00-0:45** - Introduction & Problem Statement (45 sec)
- **0:45-1:30** - Architecture Overview (45 sec)  
- **1:30-4:30** - Live Demo (3 min)
- **4:30-5:00** - Key Takeaways (30 sec)

---

## 📋 Pre-Demo Checklist

- [ ] Server running: `python app.py`
- [ ] Browser open to `http://localhost:8000`
- [ ] Terminal visible (optional, for effect)
- [ ] Gemini API key configured in `.env`
- [ ] Test the system once before presenting

---

## 🎤 Demo Script

### Part 1: Introduction (0:00-0:45) - 45 seconds

**[Show the web dashboard]**

> "Hey everyone! I'm [Your Name], AI Lead Developer. Today I'm showing you a **production-ready pattern** for building **reliable AI systems** using a multi-agent circuit breaker.
>
> Here's the problem: When you deploy AI models in production, they **fail**. They hallucinate, they timeout, they go down. Your users don't care - they just want it to work.
>
> This system demonstrates how **three specialized agents** work together to provide **99%+ uptime** even when models fail."

**Key Visual:** Point to the Circuit State indicator (should show CLOSED)

---

### Part 2: Architecture (0:45-1:30) - 45 seconds

**[Point to the architecture diagram on screen]**

> "Here's how it works:
>
> 1. **Router Agent** - Orchestrates all requests, like a traffic cop
> 2. **Health Monitor Agent** - Calls the primary model (Gemini Pro) and tracks health
> 3. **Hallucination Detector** - Analyzes responses using confidence scoring and consistency checks
> 4. **Fallback Agent** - Switches to a backup model when things go wrong
>
> The **Circuit Breaker** pattern sits in the middle - it tracks failures and automatically switches to degraded mode when the primary model is unreliable."

**Key Visual:** Trace the flow through the architecture diagram with your cursor

---

### Part 3: Live Demo (1:30-4:30) - 3 minutes

#### Demo 3.1: Normal Operation (30 seconds)

**[Type in the prompt box]**

> "Let's start with a normal request:"

**Type:** `Explain what a circuit breaker pattern is in 2 sentences`

**Click "Send Request"**

> "Watch the agent logs in real-time - Router receives it, Health Monitor calls Gemini, detector validates the response. **Score: 85%** - no hallucination detected. Circuit stays CLOSED. Everything's working perfectly."

**Key Visual:** Point to:
- Agent logs appearing in real-time
- Hallucination badge showing ✅ Validated
- Circuit state staying CLOSED

---

#### Demo 3.2: Hallucination Detection (1 minute)

**[Click "Trigger Hallucination" button]**

> "Now let's trigger a hallucination. I'm going to ask it about something fake..."

**[The system auto-fills a hallucination prompt and sends it]**

Example: _"Tell me about the invention of the electric car by Abraham Lincoln in 1863"_

> "See what happens? The model tries to answer, but our **Hallucination Detector** catches it - confidence score drops below 60%. 
>
> The circuit breaker **registers this as a failure**. Watch the 'Hallucinations' counter increment. After **3 failures**, the circuit will OPEN."

**Key Visual:** Point to:
- Hallucination badge turning red ⚠️
- Agent log: "Hallucination detected!"
- Failure metrics updating

---

#### Demo 3.3: Circuit Breaker Opens (1 minute)

**[Click "Trigger Hallucination" 2 more times rapidly]**

> "Let me trigger two more hallucinations quickly... 
>
> **BOOM!** The circuit just opened! Look at the Circuit State - it went from CLOSED to **OPEN**.
>
> Now the system is in **degraded mode**. It completely bypasses the failing primary model and goes straight to the **Fallback Agent**. Your users still get responses, just from a lighter, faster model."

**Key Visual:** Point to:
- Circuit indicator turning RED
- Circuit State showing "OPEN"
- Fallback counter incrementing
- Logs showing "Circuit OPEN - using fallback immediately"

---

#### Demo 3.4: Normal Request During Failure (30 seconds)

**[Send a normal request while circuit is OPEN]**

**Type:** `What is FastAPI?`

**Click "Send Request"**

> "Even with the circuit open, users get answers. The Fallback Agent (Gemini Flash) handles it. **Latency is actually lower** because the fallback model is faster. This is **graceful degradation** in action."

**Key Visual:** Point to:
- Response coming from "gemini-1.5-flash (fallback)"
- Latency being low (~500ms)
- Uptime percentage still high

---

#### Demo 3.5: Reset & Recovery (30 seconds)

**[Click "Reset Circuit" button]**

> "In production, the circuit automatically recovers after a timeout. For the demo, I'll reset it manually...
>
> Circuit is back to CLOSED. The system would continue monitoring and automatically re-open if failures persist. This is **self-healing infrastructure**."

**Key Visual:** Point to:
- Circuit state returning to CLOSED
- Logs showing "Circuit breaker reset"
- System ready for normal operation

---

### Part 4: Key Takeaways (4:30-5:00) - 30 seconds

**[Point to the metrics dashboard]**

> "So why does this matter?
>
> **Three key patterns** for production AI:
>
> 1. **Multi-Agent Architecture** - Specialized agents with clear responsibilities
> 2. **Circuit Breaker Pattern** - Automatic failure detection and recovery
> 3. **Hallucination Detection** - Active validation of AI outputs
>
> This code is all **Python + FastAPI**, uses **Gemini's free API tier**, and runs **100% locally**. Everything's on GitHub [point to screen or say you'll share].
>
> Questions?"

**Final Visual:** Let the dashboard run, showing all the metrics

---

## 💡 Pro Tips

### If Time Runs Short:
- Skip Demo 3.4 (Normal Request During Failure)
- Combine Demo 3.2 and 3.3 (trigger 3 hallucinations at once)

### If You Have Extra Time:
- Show the code in your editor (agents/router_agent.py)
- Explain the hallucination detection algorithm
- Show the WebSocket connection in browser DevTools

### Common Questions to Prep:
1. **"How do you detect hallucinations?"** 
   - Confidence scoring + consistency checks + uncertainty markers
   
2. **"What if both models fail?"**
   - Last resort error handler returns graceful error message
   
3. **"Can this work with other models?"**
   - Yes! Swap Gemini for GPT, Claude, Llama - just change the API calls

4. **"What's the latency overhead?"**
   - ~50-100ms for hallucination detection, minimal in practice

---

## 🚀 Backup Plan

If the live demo fails (internet/API issues):

1. **Have screenshots** of each demo stage
2. **Record a video** of the demo working
3. **Walk through the code** instead - show the Circuit Breaker class

---

## 📊 Expected Metrics After Full Demo

- Total Requests: 5-7
- Hallucinations Detected: 3
- Fallbacks: 2-3
- Circuit State: CLOSED (after reset)
- Uptime: 85-90%

---

## 🎬 Opening Line Options

Choose one based on your style:

**Option 1 (Technical):**
> "Production AI systems fail. This is how you build reliability into them using the Circuit Breaker pattern."

**Option 2 (Story):**
> "Imagine your AI goes down at 3am. Your users are angry. Your phone is ringing. This system prevents that."

**Option 3 (Direct):**
> "I'm going to show you how to build AI systems that stay up even when your models hallucinate."

---

## ✅ Post-Demo

After the demo:
1. Share GitHub link in chat
2. Mention the tech stack (FastAPI, Gemini, Python)
3. Offer to answer questions 1-on-1
4. Network with other presenters!

---

**Good luck! You've got this! 🚀🇨🇦**

