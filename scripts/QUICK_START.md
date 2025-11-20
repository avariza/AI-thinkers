# ⚡ Quick Start Guide - AI Ops Circuit Breaker

**Get running in 5 minutes!**

---

## 🚀 Setup Steps

### 1. Get Gemini API Key (2 minutes)

1. Go to: https://makersuite.google.com/app/apikey
2. Sign in with Google account
3. Click "Create API Key"
4. Copy the key

**It's free!** No credit card required.

---

### 2. Install uv (1 minute)

```bash
# Install uv (if not already installed)
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Windows:**
```powershell
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

---

### 3. Install Project (1 minute)

```bash
# Navigate to project
cd AI-thinkers

# Run setup script (Mac/Linux) - RECOMMENDED
chmod +x setup.sh
./setup.sh

# Or manually:
uv venv
source .venv/bin/activate
uv pip install -e .
```

**Windows (manual):**
```bash
uv venv
.venv\Scripts\activate
uv pip install -e .
```

---

### 4. Configure (30 seconds)

```bash
# Copy template
cp env_template.txt .env

# Edit .env and add your API key
# GEMINI_API_KEY=your_actual_key_here
```

Or create `.env` manually with:
```
GEMINI_API_KEY=your_gemini_api_key_here
```

---

### 5. Run (30 seconds)

```bash
# Activate virtual environment if not already
source .venv/bin/activate  # Mac/Linux
# or
.venv\Scripts\activate  # Windows

# Run the app
python app.py
```

You should see:
```
🚀 Initializing AI Ops Circuit Breaker System...
✅ System initialized successfully!
   Primary Model: gemini-1.5-pro
   Fallback Model: gemini-1.5-flash
```

---

### 6. Open Browser

Go to: **http://localhost:8000**

You should see the dashboard! 🎉

---

## ✅ Verify It Works

1. **Type a prompt**: "What is machine learning?"
2. **Click "Send Request"**
3. **Watch the logs** populate in real-time
4. **Check metrics** update

If you see a response, you're good to go! ✅

---

## 🎯 Prepare for Demo (5 minutes)

### Test the Full Flow

1. **Normal request**: Try 2-3 different prompts
2. **Trigger hallucination**: Click "Trigger Hallucination" button
3. **Repeat 2 more times**: Circuit should OPEN
4. **Send normal request**: Should use fallback
5. **Reset circuit**: Click "Reset Circuit"

### Practice Your Timing

1. Open `DEMO_SCRIPT.md`
2. Follow the script while doing the demo
3. Time yourself - should be 4-5 minutes
4. Repeat until comfortable

---

## 🐛 Troubleshooting

### "ModuleNotFoundError"
```bash
# Make sure virtual environment is activated
source .venv/bin/activate
uv pip install -e .
```

### "Gemini API Error"
```bash
# Check your API key
cat .env

# Make sure it starts with "AI" and has no spaces
# GEMINI_API_KEY=AIzaSy...
```

### "Port 8000 in use"
```bash
# Kill the process
lsof -ti:8000 | xargs kill -9

# Or change port in app.py (line ~200)
port=8001
```

### "Cannot connect to WebSocket"
- Refresh the browser
- Clear cache
- Try incognito mode
- Disable browser extensions

---

## 📚 Next Steps

### For the Demo
1. ✅ Read `DEMO_SCRIPT.md` (5-minute script)
2. ✅ Read `PRESENTATION_TIPS.md` (pro tips)
3. ✅ Practice 2-3 times
4. ✅ Test on presentation laptop

### For Learning
1. 📖 Read `README.md` (full documentation)
2. 🔍 Explore the code:
   - `app.py` - Main application
   - `agents/` - Agent implementations
   - `core/` - Circuit breaker logic
3. 🎨 Customize for your needs

---

## 💡 Pro Tips

### Make It Yours

**Easy customizations:**
- Change colors in `static/style.css`
- Add your name/company in `static/index.html`
- Adjust thresholds in `config.py`
- Add custom hallucination prompts in `static/app.js`

### Demo Day Checklist

Day of presentation:
- [ ] Laptop fully charged
- [ ] Test on venue WiFi
- [ ] Browser full screen (F11)
- [ ] Terminal font size large
- [ ] App running before your turn
- [ ] `.env` file configured
- [ ] Demo script open on phone

---

## 🎬 Quick Demo Flow

**For when you're short on time:**

1. **Show dashboard** (10 sec)
   - "This is a multi-agent AI reliability system"

2. **Send normal request** (20 sec)
   - Watch logs, show it working

3. **Trigger 3 hallucinations** (30 sec)
   - Circuit opens! Show the state change

4. **Send request with circuit open** (20 sec)
   - Still works! Fallback model

5. **Explain why it matters** (30 sec)
   - Production reliability, graceful degradation

**Total: ~2 minutes minimum viable demo**

---

## 🆘 Emergency Contacts

If nothing works:

**Plan A**: Show backup video of demo
**Plan B**: Walk through code + architecture
**Plan C**: Explain concept with slides/whiteboard

**Remember**: The concept matters more than the live demo!

---

## 🎉 You're Ready!

You now have:
- ✅ Working application
- ✅ Demo script (5 min)
- ✅ Presentation tips
- ✅ Troubleshooting guide

**Time to shine! 🌟**

---

## 📞 Support

**Resources:**
- Full docs: `README.md`
- Demo script: `DEMO_SCRIPT.md`
- Presentation tips: `PRESENTATION_TIPS.md`

**Community:**
- AI Tinkerers Montreal: https://montreal.aitinkerers.org

**Good luck with your presentation! 🚀🇨🇦**

