# OmniCut AI Studio 🎬⚡
### 0.001% Autonomous Multi-Genre Viral Clipping & AI Editorial Studio

> **Multi-Genre Scope:** CarryMinati • India's Got Latent (Samay Raina) • IShowSpeed • MrBeast • Tanmay Bhat • Kai Cenat • GTA 6  
> **Audience Balance:** 55% Indian Viral Market / 45% International High-RPM Market  
> **24/7 Autonomy:** Zero-Cost Cloud GitHub Actions Cron + High-Speed Residential Local Daemon  

---

## 🌟 Why OmniCut?

Existing clipping bots produce generic, centered template cuts with bad typography and robotic pacing. **OmniCut AI Studio** is engineered from the ground up as a self-governing 15-department AI studio that crafts human-indistinguishable, high-retention vertical short-form video:

1. **Optical Motion Focus Tracking:**
   Uses OpenCV Pyramidal Lucas-Kanade optical flow with camera ego-motion subtraction to dynamically track active subjects and characters rather than applying static center cropping.
2. **Dual-Layer & Multi-Layout Support:**
   - `camera`: Streamer facecam pinned top (32%), gameplay/stage full width bottom (68%).
   - `track`: Dynamic 9:16 full-bleed continuous tracking with smooth easing.
   - `overview`: Dual perspective with wide angle context + active punch-in.
3. **Retention Subtitle Engine:**
   Word-by-word animated ASS subtitles (Hormozi / MrBeast style) with active word pop (`\fscx115\fscy115`), high-contrast colors (Electric Yellow, Hot Coral, Mint Green), and native Devanagari font rendering (Nirmala UI, Noto Sans).
4. **Three-Beat Story Arc:**
   Enforces narrative discipline:
   - **Setup / Hook (0-3s):** Bold hook card and immediate visual question.
   - **Tension / Escalation:** Pacing acceleration, rising audio stinger, subtle camera zoom.
   - **Payoff / Climax:** Punch-in zoom (1.18x-1.25x), audio impact stinger, and resolution.
5. **Permanent 100% Free 24/7 Autonomy (No Railway / No Oracle Needed):**
   - **Cloud Cron (`.github/workflows/autocut-cron.yml`):** Runs on GitHub Actions' 100% free runner minutes every 3 hours, waking up even when all personal computers are off.
   - **Hybrid State Ledger (`omnicut/cloud/supabase_sync.py`):** Supabase PostgreSQL + local SQLite fallback with atomic lease fencing (`worker_lease_seconds`) to guarantee zero duplicate publishing between cloud and local workers.
   - **Windows Background Service (`scripts/setup_windows_service.bat`):** 1-click installer registering a silent Windows Task Scheduler background worker that auto-runs on login utilizing high-speed residential IP.

---

## 🚀 Quick Start Guide

### 1. Installation
```bash
git clone https://github.com/amulbutter-web/omnicut-ai-studio.git
cd omnicut-ai-studio
pip install -r requirements.txt
pip install -e .
```

### 2. Verify Render Engine (Synthetic Demo)
```bash
python scripts/test_demo_render.py
```

### 3. Run Automated Test Suite
```bash
pytest tests -v
```

### 4. Seed Multi-Genre Queue
```bash
python scripts/seed_creators.py
```

### 5. Start 24/7 Local Daemon
```bash
python scripts/omnicut_daemon.py
```

### 6. Install as Automatic Windows Service
Right-click `scripts/setup_windows_service.bat` and select **Run as Administrator**.

---

## 🔒 Security & Privacy

- Sensitive tokens (`INSTAGRAM_ACCESS_TOKEN`, `SUPABASE_KEY`, `GROQ_API_KEYS`) are stored strictly in `.env` or GitHub Repository Secrets.
- Video files, cache, and raw downloads are completely excluded by `.gitignore`.

---

## ⚖️ Rights & Attribution Policy

All seeded and curated creators operate under documented clipping policies or fair-use commentary standards. OmniCut injects proper creator credits into every caption and permalink.
