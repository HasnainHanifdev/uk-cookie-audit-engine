import csv
import time
from playwright.sync_api import sync_playwright

# ==========================================
# LAYER 1: CONFIG, TEMPLATES & MANUAL MAPS
# ==========================================
CONFIG = {"PRIMARY_ACTION": "REJECT", "WAIT_TIME": 1}

CMP_TEMPLATES = {
    "onetrust": {"detect": ["onetrust", "ot-sdk", "cookielaw"], "step1": "#onetrust-reject-btn-handler", "step2": "button.ot-pc-refuse-all-handler"},
    "sourcepoint": {"detect": ["sourcepoint", "sp_message_iframe", "sp_choice_type"], "step1": "button.sp_choice_type_11", "step2": "button.sp_choice_type_12"},
    "cookiebot": {"detect": ["cookiebot", "CybotCookiebotDialog"], "step1": "#CybotCookiebotDialogBodyLevelButtonLevelOptinDeclineAll", "step2": None},
    "quantcast": {"detect": ["quantcast", "qc-cmp"], "step1": ".qc-cmp2-summary-buttons button:last-child", "step2": None}
}

MANUAL_SELECTORS = {
    "https://www.marksandspencer.com": {"step1": "#onetrust-pc-btn-handler", "step2": "button.ot-pc-refuse-all-handler"},
    "https://www.channel4.com": {"step1": "button.sp_choice_type_11", "step2": "button.sp_choice_type_12"},
    "https://www.ikea.com/gb/en/": {"step1": "button[data-testid='uc-deny-all-button']", "step2": None},
    "https://www.nhs.uk": {"step1": "#CybotCookiebotDialogBodyLevelButtonLevelOptinDeclineAll", "step2": None},
    "https://www.gov.uk": {"step1": "button[aria-label='Hide cookie message']", "step2": None},
    "https://www.hm.com": {"step1": "button[data-test='cookie-notice-decline']", "step2": None}
}

UK_WEBSITES = [
    "https://www.asda.com", "https://www.tesco.com", "https://www.sainsburys.co.uk", 
    "https://www.boots.com", "https://www.britishairways.com",
    "https://www.theguardian.com", "https://www.independent.co.uk", "https://www.mirror.co.uk",
    "https://www.argos.co.uk", "https://www.currys.co.uk", "https://www.hm.com",
    "https://www.nhs.uk", "https://www.gov.uk",
    "https://www.bbc.co.uk", "https://www.sky.com", "https://www.channel4.com",
    "https://www.marksandspencer.com", "https://www.johnlewis.com", "https://www.next.co.uk", "https://www.ikea.com/gb/en/"
]

TRACKING_DOMAINS = ["google-analytics", "googletagmanager", "facebook", "doubleclick", "hotjar", "clarity", "tiktok"]

# ==========================================
# LAYER 2: THE ENGINE
# ==========================================
def detect_cmp_deep(page):
    try:
        content = page.content().lower()
        for cmp_name, template in CMP_TEMPLATES.items():
            if any(sig in content for sig in template["detect"]): return cmp_name
    except: pass
    for frame in page.frames:
        try:
            frame_url = frame.url.lower()
            for cmp_name, template in CMP_TEMPLATES.items():
                if any(sig in frame_url for sig in template["detect"]): return cmp_name
        except: pass
    return "unknown"

def click_selector_deep(page, selector):
    try:
        btn = page.wait_for_selector(selector, timeout=3000)
        if btn: btn.click(force=True); return True
    except: pass
    for frame in page.frames:
        try:
            btn = frame.wait_for_selector(selector, timeout=2000)
            if btn: btn.click(force=True); return True
        except: pass
    return False

def generic_scan(page, step=1):
    action = CONFIG["PRIMARY_ACTION"].upper()
    try: elements = page.locator('button, a, [role="button"], div[role="button"]').all()
    except: elements = []
    
    best_btn = None; best_score = -1
    for el in elements:
        try:
            if not el.is_visible(): continue
            text = (el.text_content() or "").lower().strip()
            if len(text) < 2: continue
            score = 0
            if action == "REJECT":
                if any(k in text for k in ['reject', 'deny', 'decline', 'opt-out', 'necessary only']): score = 10
                elif step > 1 and any(k in text for k in ['confirm', 'save', 'apply', 'done', 'my choices']): score = 9
                elif step < 2 and any(k in text for k in ['manage', 'preferences', 'settings']): score = 5
                elif any(k in text for k in ['accept', 'agree']): score = -10
            if score > best_score: best_score = score; best_btn = el
        except: continue

    if best_btn and best_score > 0:
        try: best_btn.click(force=True, timeout=2000); return True, best_score
        except: return False, 0
    return False, 0

def run_audit():
    print(f"🚀 Starting Final 11-Win Engine | Goal: {CONFIG['PRIMARY_ACTION']}")
    start_time = time.time()
    
    with open('uk_cookie_audit_results.csv', mode='w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow(["URL", "CMP Detected", "Total Cookies", "Tracking Requests", "Status", "Screenshot"])

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=['--disable-blink-features=AutomationControlled', '--no-sandbox'])
            context = browser.new_context(locale='en-GB', timezone_id='Europe/London', viewport={'width': 1920, 'height': 1080}, user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')

            for url in UK_WEBSITES:
                context.clear_cookies()
                page = context.new_page()
                tracking_requests = []
                def handle_request(request):
                    if any(domain in request.url for domain in TRACKING_DOMAINS): tracking_requests.append(request.url)
                page.on("request", handle_request)
                
                safe_name = url.split('//')[1].replace('www.', '').replace('/', '_')

                try:
                    print(f"\n🌐 Auditing: {url}")
                    page.goto(url, wait_until="domcontentloaded", timeout=15000)
                    page.wait_for_timeout(2500)
                    
                    cmp_detected = detect_cmp_deep(page)
                    print(f"   🔍 CMP Detected: {cmp_detected.upper()}")

                    screenshot_before = f"screenshots/{safe_name}_before.png"
                    try:
                        page.screenshot(path=screenshot_before, full_page=False)
                    except Exception:
                        pass
                    writer.writerow([url, cmp_detected, len(context.cookies()), len(tracking_requests), "Baseline", screenshot_before])

                    success = False
                    template = CMP_TEMPLATES.get(cmp_detected)
                    manual = MANUAL_SELECTORS.get(url)

                    # --- SPECIAL SKY.COM FLOW (Hardcoded based on Codegen) ---
                    if url == "https://www.sky.com":
                        print("   🛠️ Executing Custom Sky Flow...")
                        try:
                            frame = page.frame_locator("iframe[title='SP Consent Message']")
                            # Step 1: Click the Manage button (div)
                            frame.locator("div").nth(5).click()
                            page.wait_for_timeout(2000)
                            # Step 2: Click the final Reject/Save button (Try both Sourcepoint IDs)
                            try:
                                frame.locator("button.sp_choice_type_12").click()
                            except:
                                frame.locator("button.sp_choice_type_13").click()
                            success = True
                            print("   ✅ Sky Custom Flow: SUCCESS")
                        except Exception as e:
                            print(f"   ⚠️ Sky Custom Flow failed: {e}")

                    # --- STANDARD FLOWS ---
                    if not success:
                        step1_done = False
                        if template and template.get("step1"):
                            if click_selector_deep(page, template["step1"]):
                                print(f"   ✅ Step 1: Used {cmp_detected} template"); step1_done = True; success = True if not template.get("step2") else False
                                
                        if not step1_done and manual and manual.get("step1"):
                            if click_selector_deep(page, manual["step1"]):
                                print(f"   ✅ Step 1: Used Manual Map"); step1_done = True; success = True if not manual.get("step2") else False
                                
                        if not step1_done:
                            clicked, score = generic_scan(page, step=1)
                            if clicked: 
                                print(f"   ⚠️ Step 1: Generic scan clicked (Score: {score})")
                                success = True if score != 5 else False

                        if not success:
                            print(f"   🧠 Step 2: Executing secondary action...")
                            page.wait_for_timeout(2000)
                            step2_success = False
                            if template and template.get("step2"): step2_success = click_selector_deep(page, template["step2"])
                            if not step2_success and manual and manual.get("step2"): step2_success = click_selector_deep(page, manual["step2"])
                            if not step2_success:
                                clicked2, _ = generic_scan(page, step=2)
                                if clicked2: step2_success = True
                            if step2_success:
                                success = True
                                print(f"   ✅ Step 2: Confirmed")

                    # --- RECORD RESULT ---
                    if success:
                        screenshot_after = f"screenshots/{safe_name}_after.png"
                        try:
                            page.screenshot(path=screenshot_after, full_page=False)
                        except Exception:
                            pass
                        writer.writerow([url, cmp_detected, len(context.cookies()), len(tracking_requests), "EXECUTED", screenshot_after])
                        print(f"   🎯 RESULT: SUCCESS")
                    else:
                        fail_shot = f"screenshots/{safe_name}_failed.png"
                        page.screenshot(path=fail_shot, full_page=False)
                        writer.writerow([url, cmp_detected, "N/A", "N/A", "FLAGGED FOR MANUAL MAPPING", fail_shot])
                        print(f"   ⚠️ RESULT: FLAGGED")

                except Exception as e:
                    print(f"❌ Failed on {url}: {e}")
                    writer.writerow([url, "ERROR", "N/A", "N/A", "BLOCKED BY ANTI-BOT/IP", "N/A"])
                finally:
                    page.close()

            browser.close()
    end_time = time.time()
    print(f"\n🎉 Audit Complete! Total time: {round(end_time - start_time, 1)} seconds.")

if __name__ == "__main__":
    run_audit()
