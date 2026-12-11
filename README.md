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

## 📬 Contact
Built by Hasnain Hanif — available for custom automation & compliance auditing projects.
