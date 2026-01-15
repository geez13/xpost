import tkinter
import customtkinter
import pandas as pd
import threading
import os
import time
import json
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.core.os_manager import ChromeType
import subprocess
import csv
import random

customtkinter.set_appearance_mode("Dark")
customtkinter.set_default_color_theme("blue")

class App(customtkinter.CTk):
    def __init__(self):
        super().__init__()

        self.title("X Post Automation Bot")
        self.geometry("700x600")
        self.protocol("WM_DELETE_WINDOW", self.on_closing)

        # Grid configuration
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # Header
        self.header_frame = customtkinter.CTkFrame(self)
        self.header_frame.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="ew")
        
        self.label_title = customtkinter.CTkLabel(self.header_frame, text="X Reply Chain Automation", font=customtkinter.CTkFont(size=20, weight="bold"))
        self.label_title.pack(padx=20, pady=10)

        # Input Frame
        self.input_frame = customtkinter.CTkFrame(self)
        self.input_frame.grid(row=1, column=0, padx=20, pady=10, sticky="ew")

        # Load Data Button
        self.btn_load = customtkinter.CTkButton(self.input_frame, text="Load Data from Sheet", command=self.load_data)
        self.btn_load.grid(row=0, column=0, padx=10, pady=10)

        # Anchor URL Input
        self.entry_url = customtkinter.CTkEntry(self.input_frame, placeholder_text="Anchor URL (e.g., https://x.com/user/status/123...)", width=400)
        self.entry_url.grid(row=0, column=1, padx=10, pady=10)

        # Button Frame
        self.btn_frame = customtkinter.CTkFrame(self.input_frame, fg_color="transparent")
        self.btn_frame.grid(row=0, column=2, padx=10, pady=10)

        # Open Browser Button
        self.btn_browser = customtkinter.CTkButton(self.btn_frame, text="1. Open Browser (Login)", command=self.open_browser, fg_color="blue")
        self.btn_browser.pack(pady=(0, 5))

        # Start Button
        self.btn_start = customtkinter.CTkButton(self.btn_frame, text="2. Start Automation", command=self.start_automation_thread, fg_color="green", state="disabled")
        self.btn_start.pack(pady=(5, 0))

        # Stop Button
        self.btn_stop = customtkinter.CTkButton(self.btn_frame, text="Stop / Pause", command=self.stop_automation, fg_color="red", state="disabled")
        self.btn_stop.pack(pady=(5, 0))

        # Checkbox: Auto-Like
        self.checkbox_autolike = customtkinter.CTkCheckBox(self.btn_frame, text="Auto-Like")
        self.checkbox_autolike.pack(pady=(10, 0))
        self.checkbox_autolike.select() # Default ON

        # Speed Options
        self.label_speed = customtkinter.CTkLabel(self.btn_frame, text="Speed Profile:")
        self.label_speed.pack(pady=(5, 0))
        self.option_speed = customtkinter.CTkOptionMenu(self.btn_frame, values=["Fast", "Medium", "Slow"])
        self.option_speed.pack(pady=(0, 0))
        self.option_speed.set("Medium") # Default

        # Scrollable Frame for Tweets
        self.scrollable_frame = customtkinter.CTkScrollableFrame(self, label_text="Tweet Chain Content")
        self.scrollable_frame.grid(row=2, column=0, padx=20, pady=10, sticky="nsew")
        self.scrollable_frame.grid_columnconfigure(0, weight=1)

        self.tweet_entries = []

        # Footer / Log
        self.log_textbox = customtkinter.CTkTextbox(self, height=100)
        self.log_textbox.grid(row=3, column=0, padx=20, pady=(10, 20), sticky="ew")
        self.log_textbox.insert("0.0", "System Ready.\n")
        self.log_textbox.configure(state="disabled")

        # Save Button (Bottom)
        self.btn_save = customtkinter.CTkButton(self, text="Save Data Locally", command=self.save_data)
        self.btn_save.grid(row=4, column=0, padx=20, pady=(0, 20))

        # Internal State
        self.driver = None
        self.driver = None
        self.is_running = False
        self._load_saved_state()

    def _load_saved_state(self):
        # Load Last Anchor URL
        if os.path.exists("state.json"):
            try:
                with open("state.json", "r") as f:
                    state = json.load(f)
                    last_url = state.get("last_anchor_url", "")
                    if last_url:
                        self._update_entry_url(last_url)
                        self.log(f"Restored last Anchor URL.")
            except Exception as e:
                self.log(f"Error loading state: {e}")

    def _save_state(self, url):
        # Save Anchor URL
        try:
            with open("state.json", "w") as f:
                json.dump({"last_anchor_url": url}, f)
        except Exception as e:
            print(f"Error saving state: {e}")

    def _mark_tweet_completed(self, content):
        # Append to processed log
        try:
            with open("processed_tweets.txt", "a", encoding="utf-8") as f:
                f.write(content.strip() + "\n<===SEPARATOR===>\n")
        except Exception as e:
            print(f"Error saving processed tweet: {e}")

    def _get_completed_tweets(self):
        completed = set()
        if os.path.exists("processed_tweets.txt"):
            try:
                with open("processed_tweets.txt", "r", encoding="utf-8") as f:
                    # Read entire file and split by separator
                    raw = f.read()
                    items = raw.split("\n<===SEPARATOR===>\n")
                    for item in items:
                        if item.strip():
                            completed.add(item.strip())
            except Exception as e:
                self.log(f"Error reading processed log: {e}")
        return completed

    def log(self, message):
        self.log_textbox.configure(state="normal")
        self.log_textbox.insert("end", f"{message}\n")
        self.log_textbox.see("end")
        self.log_textbox.configure(state="disabled")

    def load_data(self):
        # Run in a thread to prevent UI Freezing
        self.btn_load.configure(state="disabled", text="Loading...")
        threading.Thread(target=self._load_data_thread, daemon=True).start()

    def _load_data_thread(self):
        # User provided URL
        raw_url = "https://docs.google.com/spreadsheets/d/1J2zcWqgfNXQ3xkTCEOMaCf9hD4opEBPn6pPlddlVa9Y/edit?usp=sharing"
        
        # Convert to Export URL
        if "/edit" in raw_url:
            # Extract basic parts
            base = raw_url.split("/edit")[0]
            # Extract GID if present
            gid = "247239606" # Default to the specific sheet ID from before
            if "gid=" in raw_url:
                gid = raw_url.split("gid=")[1].split("#")[0].split("&")[0]
            
            sheet_url = f"{base}/export?format=csv&gid={gid}"
        else:
            sheet_url = raw_url

        self.log(f"Fetching data from: {sheet_url}")

        try:
            # df = pd.read_csv(sheet_url) # OLD WAY
            
            # Robust loading using requests (requires 'requests' which is installed via webdriver_manager)
            import requests
            import io

            response = requests.get(sheet_url)
            response.raise_for_status()
            
            # Check if we got HTML (Login page) instead of CSV
            if "<html" in response.text[:100].lower():
                 self.log("Error: Google returned HTML. The sheet might be private. Please Make it 'Anyone with the link' > 'Viewer'.")
                 self._reset_load_button()
                 return

            # Read with robust options
            # on_bad_lines='skip' will ignore rows with too many/few fields
            df = pd.read_csv(io.StringIO(response.text), on_bad_lines='skip', engine='python')
            
            # Smart Column Detection
            if "Isi Tweet" not in df.columns:
                self.log(f"Warning: 'Isi Tweet' column not found. Inspecting data...")
                # Check if it looks like a headerless CSV (columns are numbers or data)
                # In the user's log, we saw ['271', '86', 'Asep...']. The text is likely in the 3rd column (index 2).
                if len(df.columns) >= 3:
                     self.log("Assuming the 3rd column contains the Tweet text.")
                     # Rename the 3rd column (index 2) to 'Isi Tweet'
                     df.rename(columns={df.columns[2]: "Isi Tweet"}, inplace=True)
                else:
                    # Fallback: Use the last column
                    self.log("Assuming the LAST column contains the Tweet text.")
                    df.rename(columns={df.columns[-1]: "Isi Tweet"}, inplace=True)
            
            # Filter out completed tweets
            completed_tweets = self._get_completed_tweets()
            original_count = len(df)
            
            # Filter logic: Keep rows where 'Isi Tweet' is NOT in completed set
            # Normalizing string (strip) to match saving logic
            df = df[~df["Isi Tweet"].astype(str).str.strip().isin(completed_tweets)]
            
            skipped_count = original_count - len(df)
            if skipped_count > 0:
                self.log(f"Skipped {skipped_count} tweets that were already posted.")

            # Back to main thread for UI update
            self.after(0, lambda: self.populate_list(df))
            self.log("Data loaded! Rendering lists...")

        except Exception as e:
            self.log(f"Error loading data: {e}")
        finally:
            self._reset_load_button()

    def _reset_load_button(self):
        self.after(0, lambda: self.btn_load.configure(state="normal", text="Load Data from Sheet"))

    def populate_list(self, df):
        # Clear existing
        for entry in self.tweet_entries:
            entry.destroy()
        self.tweet_entries = []

        if "Isi Tweet" not in df.columns:
             self.log(f"Error: CSV must contain 'Isi Tweet' column.\nFound columns: {list(df.columns)}")
             return

        # Prepare data for batch processing
        self.pending_tweets = []
        for index, row in df.iterrows():
            self.pending_tweets.append(str(row["Isi Tweet"]))
        
        # Start batch rendering
        self.after(10, self._render_batch)

    def _render_batch(self):
        # Render 10 items at a time to keep UI responsive
        batch_size = 10
        count = 0
        
        while self.pending_tweets and count < batch_size:
            content = self.pending_tweets.pop(0)
            index = len(self.tweet_entries)
            
            entry = customtkinter.CTkTextbox(self.scrollable_frame, height=80)
            entry.grid(row=index, column=0, padx=10, pady=5, sticky="ew")
            entry.insert("0.0", content)
            self.tweet_entries.append(entry)
            count += 1
            
        if self.pending_tweets:
            # Continue next batch
            self.after(10, self._render_batch)
        else:
            self.log(f"Ready! Total Tweets: {len(self.tweet_entries)}")

    def save_data(self):
        data = []
        for entry in self.tweet_entries:
            content = entry.get("0.0", "end").strip()
            if content:
                data.append({"Isi Tweet": content})
        
        df = pd.DataFrame(data)
        df.to_csv("local_tweets.csv", index=False)
        self.log("Saved content to local_tweets.csv")

    def open_browser(self):
        # Optional: Ask user if they want to kill existing Chrome?
        # For now, let's just log and try. If it fails, offer a "Force Kill" option or just run it.
        # But to be safe against the "Profile Locked" error loop, let's try to be smart.
        self.log("Launching Chrome for Login...")
        threading.Thread(target=self._launch_driver, daemon=True).start()

    def _kill_existing_chrome(self):
        # Helper to kill orphaned processes that might lock the profile
        try:
            if sys.platform == "darwin":
                subprocess.run(["pkill", "-f", "Google Chrome"], capture_output=True)
                subprocess.run(["pkill", "-f", "chromedriver"], capture_output=True)
                time.sleep(1)
        except:
            pass

    def _launch_driver(self):
        try:
            # Setup Selenium
            chrome_options = Options()
            script_dir = os.path.dirname(os.path.abspath(__file__))
            user_data_dir = os.path.join(script_dir, "chrome_data")
            chrome_options.add_argument(f"user-data-dir={user_data_dir}")
            chrome_options.add_argument("--start-maximized")
            
            # Anti-detection flags
            chrome_options.add_argument("--disable-blink-features=AutomationControlled") 
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option("useAutomationExtension", False)

            # DRIVER INSTALLATION
            # Use ChromeType.GOOGLE to avoid getting Canary/Beta versions if Stable is what we have.
            # This fixes the version mismatch (e.g., getting v143 driver for v131 browser).
            try:
                # First try with the persistent profile
                driver_path = ChromeDriverManager(chrome_type=ChromeType.GOOGLE).install()
                self.driver = webdriver.Chrome(service=Service(driver_path), options=chrome_options)
                self.driver.set_page_load_timeout(60)
                self.log("Loaded SAVED Profile (Login should be persistent).")
            except Exception as e:
                self.log(f"Profile locked or Driver mismatch ({e}). Retrying with TEMP Profile...")
                self.log(f"(Login will NOT be saved in this mode. Please close other Chrome instances.)")
                
                # Cleanup if possible
                self._kill_existing_chrome()
                
                # Fallback: Remove user-data-dir
                new_args = [arg for arg in chrome_options.arguments if "user-data-dir=" not in arg]
                chrome_options._arguments = new_args
                
                # Re-install driver to be sure
                driver_path = ChromeDriverManager(chrome_type=ChromeType.GOOGLE).install()
                self.driver = webdriver.Chrome(service=Service(driver_path), options=chrome_options)

            self.driver.get("https://x.com/i/flow/login")
            
            self.log("Chrome Launched!")
            self.log("PLEASE LOGIN MANUALLY NOW.")
            self.log("Once you are logged in, enter Anchor URL and click 'Start Automation'.")
            
            self.btn_start.configure(state="normal") # Enable start button
            self.btn_browser.configure(state="disabled") # Disable open button

        except Exception as e:
            self.log(f"Error launching browser: {e}")

    def start_automation_thread(self):
        if not self.tweet_entries:
            self.log("Error: No tweets loaded.")
            return
        
        anchor_url = self.entry_url.get().strip()
        if not anchor_url:
            self.log("Error: Please provide an Anchor URL.")
            return

        if not self.driver:
             self.log("Error: Browser not open. Click 'Open Browser' first.")
             return
            
        self.is_running = True
        self.btn_start.configure(state="disabled")
        self.btn_stop.configure(state="normal")
        threading.Thread(target=self.run_automation, args=(anchor_url,), daemon=True).start()

    def stop_automation(self):
        self.is_running = False
        self.log("Stopping automation requested...")
        self.btn_start.configure(state="normal")
        self.btn_stop.configure(state="disabled")

    def run_automation(self, start_url):
        self.log("Starting automation loop...")
        
        # SPEED PROFILES
        # Define cooldown ranges (min, max) for different profiles
        SPEED_PROFILES = {
            "Fast":   {"buffer": (1, 2), "type": (0.3, 0.7), "net": (2, 3), "cool": (1, 3)},
            "Medium": {"buffer": (2, 4), "type": (0.8, 1.5), "net": (3, 5), "cool": (5, 12)},
            "Slow":   {"buffer": (4, 7), "type": (1.5, 3.0), "net": (5, 8), "cool": (15, 30)}
        }
        
        selected_speed = self.option_speed.get()
        profile = SPEED_PROFILES.get(selected_speed, SPEED_PROFILES["Medium"])
        self.log(f"Using Speed Profile: {selected_speed}")

        try:
            current_url = start_url
            
            # Retrieve tweets from UI
            tweets_to_post = []
            for entry in self.tweet_entries:
                tweets_to_post.append(entry.get("0.0", "end").strip())

            for i, tweet_content in enumerate(tweets_to_post):
                if not tweet_content: continue
                if not self.is_running: break
                
                self.log(f"Processing Tweet {i+1}/{len(tweets_to_post)}")
                
                # NAVIGATION WITH AUTO-REFRESH RETRY LOGIC
                # We wrap this in a loop to allow "Redo Cycle" if specific "Refresh" errors occur
                max_cycle_retries = 3
                cycle_attempt = 0
                
                while cycle_attempt < max_cycle_retries:
                    cycle_attempt += 1
                    if not self.is_running: break
                    
                    page_load_success = False
                    
                    # 1. Navigate / Refresh
                    load_retries = 5
                    for attempt in range(load_retries):
                        try:
                            if attempt == 0 and cycle_attempt == 1:
                                self.driver.get(current_url)
                            else:
                                self.log(f"Refreshing page (Load/Retry attempt)...")
                                self.driver.refresh()
                            
                            WebDriverWait(self.driver, 10).until(
                                EC.presence_of_element_located((By.CSS_SELECTOR, "[data-testid='tweetTextarea_0']"))
                            )
                            page_load_success = True
                            break
                        except:
                            pass
                    
                    if not page_load_success:
                        self.log("FAILURE: Page failed to load.")
                        break 

                    # Initial buffer (Randomized based on profile)
                    time.sleep(random.uniform(profile["buffer"][0], profile["buffer"][1])) 

                    try:
                        # 1. Click Reply Input
                        reply_input = WebDriverWait(self.driver, 10).until(
                            EC.element_to_be_clickable((By.CSS_SELECTOR, "[data-testid='tweetTextarea_0']"))
                        )
                        reply_input.click()
                        time.sleep(0.5)
                        
                        # 2. Type Tweet
                        reply_input.send_keys(tweet_content)
                        # Type delay (Randomized)
                        time.sleep(random.uniform(profile["type"][0], profile["type"][1]))

                        # 3. Click Reply Button (With Retry for "Something went wrong")
                        max_reply_attempts = 15
                        success_confirmed = False
                        
                        for reply_attempt in range(max_reply_attempts):
                            if not self.is_running: break

                            try:
                                reply_button = self.driver.find_element(By.CSS_SELECTOR, "[data-testid='tweetButtonInline']")
                                self.driver.execute_script("arguments[0].click();", reply_button)
                            except Exception as e:
                                self.log(f"Click Reply error (attempt {reply_attempt+1}): {e}")
                            
                            # Wait to let network process (Randomized based on profile)
                            time.sleep(random.uniform(profile["net"][0], profile["net"][1]))
                            
                            # PRIORITY CHECK: Success Toast
                            try:
                                toast_present = False
                                try:
                                    WebDriverWait(self.driver, 1).until(
                                        EC.presence_of_element_located((By.CSS_SELECTOR, "[data-testid='toast']"))
                                    )
                                    toast_present = True
                                except:
                                    pass
                                
                                if toast_present:
                                    try:
                                        toast_element = self.driver.find_element(By.CSS_SELECTOR, "[data-testid='toast']")
                                        toast_text = toast_element.text.lower()
                                        
                                        if "allowed" in toast_text or "refresh" in toast_text:
                                            # This is the BAD toast
                                            self.log("Detected 'Account Limit/Refresh' error!")
                                            raise Exception("RefreshRequired")
                                        
                                        # If not the bad toast, assume it's the GOOD one (Post sent)
                                        self.log("Success Toast detected! Proceding.")
                                        success_confirmed = True
                                        break
                                    except Exception as inner_e:
                                        if str(inner_e) == "RefreshRequired": raise inner_e
                                        success_confirmed = True
                                        break
                            except Exception as e:
                                if str(e) == "RefreshRequired":
                                    raise e

                            # Check for "Something went wrong" banner
                            try:
                                error_banner = self.driver.find_element(By.XPATH, "//*[contains(text(), 'Something went wrong') or contains(text(), 'kesalahan')]")
                                if error_banner.is_displayed():
                                    self.log(f"Warning: 'Something went wrong'. Retrying ({reply_attempt+1}/{max_reply_attempts})...")
                                    continue 
                            except:
                                pass
                                
                            break

                        if success_confirmed:
                            pass
                        else:
                            pass 

                        # 4. Final verification & View Click
                        WebDriverWait(self.driver, 15).until(
                            EC.presence_of_element_located((By.CSS_SELECTOR, "[data-testid='toast']"))
                        )
                        
                        toast_el = self.driver.find_element(By.CSS_SELECTOR, "[data-testid='toast']")
                        if "allowed" in toast_el.text.lower() or "refresh" in toast_el.text.lower():
                             raise Exception("RefreshRequired")

                        view_btn_xpath = "//div[@data-testid='toast']//span[contains(text(), 'View') or contains(text(), 'Lihat')]"
                        view_button = WebDriverWait(self.driver, 5).until(
                            EC.element_to_be_clickable((By.XPATH, view_btn_xpath))
                        )
                        view_button.click()
                        self.log("Clicked 'View' - Navigating to new tweet.")
                        
                        break 

                    except Exception as e:
                        if "RefreshRequired" in str(e) or "Refresh" in str(e):
                            self.log("Error: Account action limit. Refreshing and Retrying Cycle...")
                            continue 
                        
                        self.log(f"Automation Error: {e}")
                        break
                
                # After Cycle Loop
                try:
                    WebDriverWait(self.driver, 10).until(lambda d: d.current_url != current_url)
                    current_url = self.driver.current_url
                    self.log(f"New Anchor URL: {current_url}")
                    
                    self.after(0, lambda url=current_url: self._update_entry_url(url))
                    self._save_state(current_url)
                    
                    # AUTO-LIKE FEATURE (OPTIONAL)
                    if self.checkbox_autolike.get() == 1:
                        try:
                            self.log("Auto-Liking new tweet...")
                            try:
                                like_btn = WebDriverWait(self.driver, 5).until(
                                    EC.element_to_be_clickable((By.CSS_SELECTOR, "[data-testid='like']"))
                                )
                                time.sleep(random.uniform(0.5, 1.5))
                                try:
                                    like_btn.click()
                                    self.log("Auto-liked successfully (Standard Click).")
                                except:
                                    self.driver.execute_script("arguments[0].click();", like_btn)
                                    self.log("Auto-liked successfully (JS Click).")
                            except Exception as e:
                                if len(self.driver.find_elements(By.CSS_SELECTOR, "[data-testid='unlike']")) > 0:
                                        self.log("Tweet already liked.")
                                else:
                                        self.log(f"Could not find Like button: {e}")
                        except Exception as e:
                            self.log(f"Auto-like setup failed: {e}")
                    else:
                        self.log("Auto-Like skipped (User preference).")

                    # ... [Remove from list] ...
                    self.after(0, self._remove_first_tweet_entry)
                    self._mark_tweet_completed(tweet_content)
                    
                    # Cooldown (Randomized based on profile)
                except:
                    if not self.is_running: break
                    self.log("Could not verify new post URL. Moving on potentially?")
                    break
            
            self.log("Automation Finished.")

        except Exception as e:
            self.log(f"Critical Automation Error: {e}")
        finally:
            self.is_running = False
            self.btn_start.configure(state="normal")
            self.btn_stop.configure(state="disabled")

    def _update_entry_url(self, url):
        self.entry_url.delete(0, "end")
        self.entry_url.insert(0, url)

    def _remove_first_tweet_entry(self):
        if self.tweet_entries:
            entry = self.tweet_entries.pop(0) # Remove from list
            entry.destroy() # Remove from UI
            
    def on_closing(self):
        if self.driver:
            self.driver.quit() # Release the profile lock!
        self.destroy()

if __name__ == "__main__":
    app = App()
    app.mainloop()
