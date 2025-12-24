import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
import time
import csv
import os

def setup_driver():
    """Initialize undetected Chrome driver"""
    options = uc.ChromeOptions()
    options.add_argument("--disable-popup-blocking")
    options.add_argument("--start-maximized")
    driver = uc.Chrome(options=options, use_subprocess=True)
    return driver

def login_youtube(driver):
    """Navigate to YouTube and wait for manual login"""
    print("Opening YouTube...")
    driver.get("https://www.youtube.com")
    time.sleep(3)

    print("\nPlease do the following in the browser:")
    print("1. Click 'Sign In' (top right)")
    print("2. Log in to your Google account")
    print("3. Wait until you see the YouTube homepage with your account")
    print("\nIMPORTANT: Keep the browser window open and visible!")

    input("\nPress Enter once you are logged in and see the YouTube homepage...")

def navigate_to_studio_content(driver):
    """Navigate to YouTube Studio Content page"""
    print("\nNavigating to YouTube Studio...")

    driver.get("https://studio.youtube.com/channel/UC/videos")

    print("Waiting for page to load...")
    time.sleep(8)

    current_url = driver.current_url
    print(f"Current URL: {current_url}")

    if "studio.youtube.com" not in current_url:
        print("\nNot on YouTube Studio yet.")
        print("The page might be asking you to verify your account or select a channel.")
        input("Please complete any verification steps in the browser, then press Enter...")
        time.sleep(3)

    print("Waiting for videos to load...")
    time.sleep(5)

def check_browser_open(driver):
    """Check if browser is still open"""
    try:
        driver.current_url
        return True
    except:
        print("\nERROR: Browser window was closed!")
        return False

def test_find_videos(driver):
    """Test function to see what video titles we can find"""
    if not check_browser_open(driver):
        return False

    try:
        current_url = driver.current_url
        print(f"Current URL: {current_url}")

        if "studio.youtube.com" not in current_url:
            print("Not on YouTube Studio page.")
            print("Let me try navigating there again...")
            driver.get("https://studio.youtube.com/channel/UC/videos")
            time.sleep(8)

        wait = WebDriverWait(driver, 20)
        video_rows = wait.until(EC.presence_of_all_elements_located(
            (By.CSS_SELECTOR, "ytcp-video-row")
        ))

        print(f"\nFound {len(video_rows)} videos. First 15 titles:")
        print("-" * 60)

        for idx, video_row in enumerate(video_rows[:15]):
            try:
                title = ""
                try:
                    title_element = video_row.find_element(By.CSS_SELECTOR, "a#video-title")
                    title = title_element.text.strip()
                except:
                    try:
                        title_element = video_row.find_element(By.CSS_SELECTOR, "a#video-title yt-formatted-string")
                        title = title_element.text.strip()
                    except:
                        try:
                            title_element = video_row.find_element(By.XPATH, ".//a[@id='video-title']")
                            title = title_element.text.strip()
                        except:
                            title = "(Could not read title)"

                print(f"{idx + 1}. '{title}'")
            except Exception as e:
                print(f"{idx + 1}. Error reading title")

        print("-" * 60)
        return True

    except Exception as e:
        print(f"Error finding videos: {str(e)}")
        return False

def find_video_by_title(driver, search_title):
    """Find a video row by searching for a title substring"""
    if not check_browser_open(driver):
        return None

    try:
        wait = WebDriverWait(driver, 20)

        video_rows = wait.until(EC.presence_of_all_elements_located(
            (By.CSS_SELECTOR, "ytcp-video-row")
        ))

        print(f"  Searching through {len(video_rows)} video rows...")

        for idx, video_row in enumerate(video_rows):
            try:
                current_title = ""

                try:
                    title_element = video_row.find_element(By.CSS_SELECTOR, "a#video-title")
                    current_title = title_element.text.strip()
                except:
                    try:
                        title_element = video_row.find_element(By.CSS_SELECTOR, "a#video-title yt-formatted-string")
                        current_title = title_element.text.strip()
                    except:
                        try:
                            title_element = video_row.find_element(By.XPATH, ".//a[@id='video-title']")
                            current_title = title_element.text.strip()
                        except:
                            continue

                if search_title.lower() in current_title.lower():
                    print(f"  Found match: '{current_title}'")
                    return video_row

            except:
                continue

        print(f"  No match found for '{search_title}'")
        return None

    except Exception as e:
        print(f"  Error searching: {str(e)}")
        return None

def set_video_visibility(driver, visibility):
    """Set video visibility on the edit page"""
    try:
        wait = WebDriverWait(driver, 10)

        # Click on "Show more" to expand all options
        try:
            show_more = driver.find_element(By.XPATH, "//ytcp-button[@id='toggle-button']")
            driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", show_more)
            time.sleep(0.5)
            show_more.click()
            time.sleep(1)
        except:
            pass

        # Scroll down to visibility section
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(1)

        # Look for the visibility radio buttons
        visibility_map = {
            'public': 'PUBLIC',
            'unlisted': 'UNLISTED',
            'private': 'PRIVATE'
        }

        radio_value = visibility_map.get(visibility.lower())
        if not radio_value:
            print(f"  Warning: Unknown visibility '{visibility}', skipping...")
            return False

        # Find and click the appropriate radio button
        try:
            radio_button = wait.until(EC.element_to_be_clickable(
                (By.XPATH, f"//tp-yt-paper-radio-button[@name='{radio_value}']")
            ))
            driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", radio_button)
            time.sleep(0.5)
            radio_button.click()
            print(f"  Set visibility to: {visibility}")
            time.sleep(1)
            return True
        except Exception as e:
            print(f"  Could not set visibility: {str(e)}")
            return False

    except Exception as e:
        print(f"  Error setting visibility: {str(e)}")
        return False

def edit_video_by_name(driver, old_name, new_name, visibility=None):
    """Find and edit a specific video by its current name"""
    if not check_browser_open(driver):
        return False

    try:
        wait = WebDriverWait(driver, 20)

        print(f"\nSearching for: {old_name}")
        video_row = find_video_by_title(driver, old_name)

        if not video_row:
            print(f"  SKIPPED: Could not find '{old_name}'")
            return False

        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", video_row)
        time.sleep(1)

        try:
            edit_button = video_row.find_element(By.CSS_SELECTOR, "button[aria-label*='Edit']")
        except:
            try:
                edit_button = video_row.find_element(By.XPATH, ".//button[contains(@aria-label, 'Edit')]")
            except:
                edit_button = video_row.find_element(By.XPATH, ".//a[contains(text(), 'Edit draft')]")

        edit_button.click()
        print(f"  Clicked edit button")

        time.sleep(5)

        title_input = wait.until(EC.presence_of_element_located(
            (By.CSS_SELECTOR, "div[id='textbox']")
        ))

        print(f"  Edit page loaded")

        # Change title
        title_input.click()
        time.sleep(0.5)

        title_input.send_keys(Keys.COMMAND + "a")
        title_input.send_keys(Keys.DELETE)
        time.sleep(0.5)

        title_input.send_keys(new_name)

        print(f"  Changed title to: {new_name}")
        time.sleep(1)

        # Set visibility if specified
        if visibility:
            set_video_visibility(driver, visibility)

        save_button = wait.until(EC.element_to_be_clickable(
            (By.CSS_SELECTOR, "ytcp-button[id='save-button']")
        ))
        save_button.click()

        print(f"  SAVED successfully")
        time.sleep(4)

        driver.back()
        time.sleep(4)

        return True

    except Exception as e:
        print(f"  ERROR: {str(e)}")
        try:
            driver.back()
            time.sleep(3)
        except:
            pass
        return False

def load_video_mapping_from_csv(csv_file):
    """Load video mapping from CSV file"""
    video_mapping = []

    if not os.path.exists(csv_file):
        print(f"Error: CSV file '{csv_file}' not found!")
        return None

    try:
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                old_name = row.get('old_name', '').strip()
                new_name = row.get('new_name', '').strip()
                visibility = row.get('visibility', '').strip().lower()

                if old_name and new_name:
                    video_mapping.append({
                        'old_name': old_name,
                        'new_name': new_name,
                        'visibility': visibility if visibility in ['public', 'unlisted', 'private'] else None
                    })

        print(f"Loaded {len(video_mapping)} videos from CSV")
        return video_mapping

    except Exception as e:
        print(f"Error reading CSV: {str(e)}")
        return None

def main():
    """Main function to process videos"""

    # Check if CSV file exists
    csv_file = 'video_mapping.csv'
    video_mapping = None

    if os.path.exists(csv_file):
        print(f"Found '{csv_file}'")
        use_csv = input("Use this CSV file? (yes/no): ").lower()
        if use_csv in ['yes', 'y']:
            video_mapping = load_video_mapping_from_csv(csv_file)

    # Fall back to hardcoded mapping if no CSV
    if not video_mapping:
        print("\nUsing hardcoded video mapping...")
        video_mapping = [
            {"old_name": "GX010430", "new_name": "12/23 - EBL Session Court A - 1", "visibility": "unlisted"},
            {"old_name": "GX020430", "new_name": "12/23 - EBL Session Court A - 2", "visibility": "unlisted"},
            {"old_name": "GX030430", "new_name": "12/23 - EBL Session Court A - 3", "visibility": "unlisted"},
            {"old_name": "GX040430", "new_name": "12/23 - EBL Session Court A - 4", "visibility": "unlisted"},
            {"old_name": "GX050430", "new_name": "12/23 - EBL Session Court A - 5", "visibility": "unlisted"},
            {"old_name": "GX060430", "new_name": "12/23 - EBL Session Court A - 6", "visibility": "unlisted"},
            {"old_name": "GX010431", "new_name": "12/23 - EBL Session Court A - 7", "visibility": "unlisted"},
            {"old_name": "GX020431", "new_name": "12/23 - EBL Session Court A - 8", "visibility": "unlisted"},
            {"old_name": "GX030431", "new_name": "12/23 - EBL Session Court A - 9", "visibility": "unlisted"},
            {"old_name": "GX040431", "new_name": "12/23 - EBL Session Court A - 10", "visibility": "unlisted"},
            {"old_name": "GX050431", "new_name": "12/23 - EBL Session Court A - 11", "visibility": "unlisted"},
            {"old_name": "GX060431", "new_name": "12/23 - EBL Session Court A - 12", "visibility": "unlisted"},
            {"old_name": "GX010438", "new_name": "12/23 - EBL Session Court B - 1", "visibility": "unlisted"},
            {"old_name": "GX020429", "new_name": "12/23 - EBL Session Court B - 2", "visibility": "unlisted"},
            {"old_name": "GX020438", "new_name": "12/23 - EBL Session Court B - 3", "visibility": "unlisted"},
            {"old_name": "GX030438", "new_name": "12/23 - EBL Session Court B - 4", "visibility": "unlisted"},
            {"old_name": "GX040438", "new_name": "12/23 - EBL Session Court B - 5", "visibility": "unlisted"},
            {"old_name": "GX050438", "new_name": "12/23 - EBL Session Court B - 6", "visibility": "unlisted"},
            {"old_name": "GX060438", "new_name": "12/23 - EBL Session Court B - 7", "visibility": "unlisted"},
            {"old_name": "GX070438", "new_name": "12/23 - EBL Session Court B - 8", "visibility": "unlisted"},
            {"old_name": "GX080438", "new_name": "12/23 - EBL Session Court B - 9", "visibility": "unlisted"},
            {"old_name": "GX090438", "new_name": "12/23 - EBL Session Court B - 10", "visibility": "unlisted"},
            {"old_name": "GX100438", "new_name": "12/23 - EBL Session Court B - 11", "visibility": "unlisted"},
            {"old_name": "GX110438", "new_name": "12/23 - EBL Session Court B - 12", "visibility": "unlisted"}
        ]

    driver = setup_driver()

    try:
        login_youtube(driver)

        if not check_browser_open(driver):
            print("Browser closed. Exiting...")
            return

        navigate_to_studio_content(driver)

        print("\n" + "="*60)
        print("TESTING VIDEO DETECTION")
        print("="*60)

        if not test_find_videos(driver):
            print("\nCould not detect videos automatically.")
            print("Please manually navigate to YouTube Studio > Content in the browser")
            input("Press Enter once you can see your videos...")
            test_find_videos(driver)

        response = input("\nDo you see your video titles listed above? (yes/no): ").lower()

        if response not in ['yes', 'y']:
            print("\nPlease check:")
            print("1. You are on studio.youtube.com/channel/UC/videos")
            print("2. Your draft videos are visible on the page")
            input("Press Enter once ready, or Ctrl+C to exit...")

        input("\nPress Enter to start processing videos, or Ctrl+C to stop...")

        print(f"\nTotal videos to process: {len(video_mapping)}")

        print("\n" + "="*60)
        print("STARTING VIDEO PROCESSING")
        print("="*60)

        success_count = 0
        failed_videos = []

        for idx, video_info in enumerate(video_mapping, 1):
            if not check_browser_open(driver):
                print("\nBrowser closed. Stopping...")
                break

            old_name = video_info['old_name']
            new_name = video_info['new_name']
            visibility = video_info.get('visibility')

            print(f"\n[{idx}/{len(video_mapping)}] Processing: {old_name}")
            print("-" * 60)

            if edit_video_by_name(driver, old_name, new_name, visibility):
                success_count += 1
            else:
                failed_videos.append(old_name)

            time.sleep(2)

        print("\n" + "="*60)
        print("PROCESSING COMPLETE")
        print("="*60)
        print(f"Successfully processed: {success_count}/{len(video_mapping)}")

        if failed_videos:
            print(f"\nFailed videos ({len(failed_videos)}):")
            for video in failed_videos:
                print(f"  - {video}")
        else:
            print("\nAll videos processed successfully!")

    except KeyboardInterrupt:
        print("\n\nScript stopped by user")
    except Exception as e:
        print(f"\nFatal error: {str(e)}")

    finally:
        if check_browser_open(driver):
            input("\nPress Enter to close the browser...")
            try:
                driver.quit()
            except:
                pass

if __name__ == "__main__":
    main()
