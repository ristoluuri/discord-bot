import asyncio
import json
import os
os.environ["PLAYWRIGHT_BROWSERS_PATH"] = "0"  # Ensures Playwright downloads browsers in temp path
import sys
from datetime import datetime
from playwright.async_api import async_playwright

# === Helper Function ===
def resource_path(relative_path):
    """
    Get absolute path to a resource.
    Works for both normal dev execution and PyInstaller bundles.
    """
    if getattr(sys, 'frozen', False):
        # Running as a PyInstaller executable
        base_path = os.path.dirname(sys.executable)
    else:
        # Running in normal Python environment
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)

# File paths for configuration and snapshot data
INVITE_CODES_FILE = resource_path('invite_codes.json')   # List of Discord invite codes
SNAPSHOT_FILE = resource_path('daily_snapshots.json')    # Stores daily member counts

# === Load invite codes ===
def load_invite_codes():
    """
    Load the invite codes from the JSON file.
    Returns a list of invite codes or empty list on failure.
    """
    try:
        with open(INVITE_CODES_FILE, 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"Failed to load invite codes: {e}")
        return []

# === Get member count for a single invite code ===
async def get_member_count(invite_code):
    """
    Scrapes Discord invite page to get the current member count.
    Uses Playwright with headless Chromium for reliable browser automation.
    """
    url = f"https://discord.com/invite/{invite_code}"
    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            await page.goto(url, timeout=60000)  # Wait up to 60s for page load
            await page.wait_for_selector("span:has-text('Members')", timeout=15000)  # Wait for member element
            text = await page.inner_text("span:has-text('Members')")
            count_str = text.replace("Members", "").strip().replace(",", "")
            return int(count_str)
    except Exception as e:
        print(f"Error with {invite_code}: {e}")
        return None
    finally:
        # Close browser to free resources
        if 'browser' in locals():
            await browser.close()

# === Scrape all invite codes ===
async def scrape_all(invite_codes):
    """
    Iterates over all invite codes and fetches member counts asynchronously.
    Returns a dictionary mapping invite_code -> member_count
    """
    results = {}
    for code in invite_codes:
        count = await get_member_count(code)
        results[code] = count
    return results

# === Snapshot persistence ===
def load_snapshots():
    """
    Load the JSON file that stores historical daily snapshots.
    Returns an empty dict if file does not exist.
    """
    if os.path.exists(SNAPSHOT_FILE):
        with open(SNAPSHOT_FILE, "r") as f:
            return json.load(f)
    return {}

def save_snapshots(data):
    """
    Save the updated snapshots dictionary to the JSON file with pretty formatting.
    """
    with open(SNAPSHOT_FILE, "w") as f:
        json.dump(data, f, indent=2)

# === Main daily task ===
async def daily_task():
    """
    Repeatedly runs every 24 hours:
      1. Loads invite codes
      2. Scrapes current member counts
      3. Stores or merges results in snapshots file
    """
    while True:
        invite_codes = load_invite_codes()  # Reload every run to allow updates

        snapshots = load_snapshots()
        today = datetime.now().strftime("%d-%m-%Y")

        if today in snapshots:
            # If a snapshot for today exists, merge new data
            print(f"Snapshot for {today} exists. Merging new data...")
            existing_data = snapshots[today]
            new_data = await scrape_all(invite_codes)
            existing_data.update(new_data)
            snapshots[today] = existing_data
            save_snapshots(snapshots)
            print(f"Snapshot updated with new symbols for {today}.")
        else:
            # Otherwise, take a fresh snapshot
            print(f"Taking snapshot for {today}...")
            data = await scrape_all(invite_codes)
            snapshots[today] = data
            save_snapshots(snapshots)
            print(f"Snapshot saved for {today}.")

        # Wait 24 hours before next scrape
        print("Sleeping for 24 hours...")
        await asyncio.sleep(86400)

# === Entry point ===
if __name__ == "__main__":
    # Run the main daily scraping task asynchronously
    asyncio.run(daily_task())
