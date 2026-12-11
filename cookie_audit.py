import csv
import time
from playwright.sync_api import sync_playwright

# --- CONFIGURATION ---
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

def run_audit():
    print("🚀 Starting Professional 20-Site UK Cookie Audit Engine...")
    
    # Open CSV to save results
    with open('uk_cookie_audit_results.csv', mode='w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow(["URL", "Scenario", "Total Cookies", "Tracking Requests", "Status", "Screenshot"])

        with sync_playwright() as p:
            # Launch browser (headless=True runs invisibly and faster)
            browser = p.chromium.launch(headless=True)
            
            # Configure UK-based environment
            context = browser.new_context(
                locale='en-GB',
                timezone_id='Europe/London',
                geolocation={'latitude': 51.5074, 'longitude': -0.1278},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            )

            for url in UK_WEBSITES:
                # CRITICAL FIX: Clear cookies before each site to isolate data
                context.clear_cookies()
                page = context.new_page()
                
                tracking_requests = []
                
                # Network Interception Setup
                def handle_request(request):
                    if any(domain in request.url for domain in TRACKING_DOMAINS):
                        tracking_requests.append(request.url)
                
                page.on("request", handle_request)
                safe_name = url.split('//')[1].replace('www.', '').replace('/', '_')

                try:
                    # --- SCENARIO 1: BEFORE INTERACTION ---
                    page.goto(url, wait_until="domcontentloaded", timeout=20000)
                    page.wait_for_timeout(3000) # Wait for JS trackers to fire
                    
                    screenshot_before = f"screenshots/{safe_name}_before.png"
                    page.screenshot(path=screenshot_before, full_page=False)
                    
                    cookies_before = context.cookies()
                    writer.writerow([url, "Before", len(cookies_before), len(tracking_requests), "Success", screenshot_before])
                    print(f"✅ {url} | Trackers: {len(tracking_requests)}")

                    # --- SCENARIO 2: CLICK REJECT (PRO VERSION) ---
                    reject_clicked = False
                    
                    # Step A: Try the main page first (Standard HTML & Shadow DOM)
                    main_selectors = ["button:has-text('Reject')", "button:has-text('Reject all')", "#onetrust-reject-btn-handler", ".fc-button.fc-cta-consent"]
                    for sel in main_selectors:
                        try:
                            btn = page.wait_for_selector(sel, timeout=1000)
                            if btn: 
                                btn.click()
                                reject_clicked = True
                                print(f"   -> Clicked on main page using: {sel}")
                                break
                        except: 
                            continue

                    # Step B: If that failed, look inside IFrames (The Glass Box)
                    if not reject_clicked:
                        try:
                            iframes = page.query_selector_all("iframe")
                            if iframes:
                                for iframe_element in iframes:
                                    frame = iframe_element.content_frame()
                                    if frame:
                                        btn = frame.wait_for_selector("button:has-text('Reject')", timeout=1000)
                                        if btn:
                                            btn.click()
                                            reject_clicked = True
                                            print("   -> Clicked INSIDE an iframe!")
                                            break
                        except:
                            pass

                    # Record the result of the click attempt
                    if reject_clicked:
                        page.wait_for_timeout(2000)
                        screenshot_after = f"screenshots/{safe_name}_after.png"
                        page.screenshot(path=screenshot_after, full_page=False)
                        writer.writerow([url, "After Reject", len(context.cookies()), len(tracking_requests), "Rejected", screenshot_after])
                    else:
                        writer.writerow([url, "After Reject", "N/A", "N/A", "No Banner Found", "N/A"])

                except Exception as e:
                    print(f"❌ Failed on {url}: {e}")
                    writer.writerow([url, "Error", "N/A", "N/A", f"Failed: {str(e)[:50]}", "N/A"])
                finally:
                    page.close()
                    time.sleep(1) # Polite delay between sites

            browser.close()
    print("\n🎉 20-Site Professional Audit Complete!")

if __name__ == "__main__":
    run_audit()
