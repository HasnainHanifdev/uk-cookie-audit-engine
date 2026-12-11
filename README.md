# 🇬🇧 UK Cookie Consent Audit Engine

A professional, hybrid-automation Python/Playwright engine designed to audit UK websites for GDPR/PECR cookie compliance. It detects Consent Management Platforms (CMPs), executes rejection flows, and captures baseline data for inconclusive sites.

## 🚀 Key Features
- **CMP Fingerprinting:** Detects OneTrust, Sourcepoint, Cookiebot, and Quantcast by scanning the main DOM *and* cross-origin iframes.
- **Hybrid Automation:** Auto-rejects standard sites; for enterprise anti-bot sites it safely captures cookies, network requests, and screenshots, then flags them as `FLAGGED FOR MANUAL MAPPING` (no crashes, no fake data).
- **100% Data Capture:** Intercepts GA4, Meta, Hotjar, Clarity, etc. and exports a structured CSV.
- **UK Emulation:** `en-GB` locale, `Europe/London` timezone, UK geolocation.

## 🛠️ Tech Stack
Python 3.12 · Playwright (Chromium) · Standard Library (csv, time)

## 🏃 How to Run
```bash
pip install playwright
playwright install chromium
python3 cookie_audit_pro.py
```
Output: `uk_cookie_audit_results.csv` + `screenshots/`

## ⚖️ Disclaimer
*This tool is for technical data collection and automated web auditing only. Output is informational for compliance review and does not constitute legal advice.*

## 📊 Project Demo & Results

This engine was stress-tested against the top 20 UK websites. Here is the visual proof of the Hybrid Architecture in action:

### 1. Automated Execution (Terminal Output)
The engine successfully detects CMPs and executes rejection flows automatically.
![Terminal Proof](assets/terminal_proof.png)

### 2. Structured Data Export (CSV Output)
Every run exports a clean, structured CSV containing cookies, network trackers, and execution status.
![CSV Proof](assets/csv_proof.png)

### 3. Visual QA Proof (Before & After)
The engine captures timestamped screenshots to prove the state of the website before and after automation.
![Visual Proof](assets/visual_proof.png)

## 📬 Contact
Built by Hasnain Hanif — available for custom automation & compliance auditing projects.
