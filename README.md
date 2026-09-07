**🔴 Live Demo:** https://plasticscan-bd.streamlit.app/ (free-tier hosting — may take ~30s to wake up on first load)

---

# ♻️ PlasticScan BD

**AI-powered plastic-waste detection & community reward system for rural Bangladesh**, built for **Climate Camp 2026** (#GenerationRestoration).

Point a phone camera at plastic waste, let AI identify the type, and earn redeemable points for collecting it — turning waste cleanup into a gamified, community-driven habit.

## How it works

1. 📷 **Spot** plastic waste in your village
2. 📱 **Scan** it with the app
3. 🏆 **Earn** points based on plastic type
4. ♻️ **Submit** the collected plastic to a local collection point
5. 🎁 **Redeem** points for rewards (mobile recharge, shop vouchers, school supplies, etc.)

## Features

- **AI detection** — Google Gemini Vision classifies the uploaded photo into one of 8 categories (PET bottle, HDPE container, PVC, polybag, styrofoam, mixed plastic, e-waste, or not-plastic), with bilingual (Bangla/English) descriptions and an eco-tip per scan.
- **Points & leaderboard** — each plastic type carries a different point value; a live leaderboard ranks top contributors.
- **Reward store** — points redeem for real incentives (mobile recharge, shop vouchers, rickshaw credit, school supplies, certificates).
- **Demo mode** — lets judges/users try the full flow instantly without an API key, by simulating a plastic type.
- **Scan history** — every scan is logged with timestamp, detected type, and points earned.

## Tech Stack

Python · Streamlit · Google Gemini Vision API (`gemini-2.5-flash`) · Pillow

## Run locally

```bash
pip install streamlit google-generativeai pillow requests
streamlit run plasticscan_bd_app.py
```

Add your Gemini API key as `GEMINI_API_KEY` in `.streamlit/secrets.toml` or as an environment variable. Without a key, the app still runs fully in **Demo Mode**.

## Impact

- Reduces plastic pollution in rural areas by creating an economic incentive to collect it
- Gamifies environmental action for youth and women as community leaders
- Combines low-cost AI (vision-language model) with a workflow designed for low-connectivity, rural use

## Roadmap

- GPS mapping of collection points
- WhatsApp integration for scan-and-submit without the web app
- Offline mode for low-connectivity areas

---
*Prototype developed for Climate Camp 2026 by Gulam Sakaria.*
