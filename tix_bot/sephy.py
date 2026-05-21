import os
import time
import concurrent.futures
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
from tix_bot.mail import send_details




class UserData:
    def __init__(self, first_name, last_name, email, phone, sent_email):
        self.first_name = first_name
        self.last_name = last_name
        self.email = email
        self.phone = phone
        self.sent_email = sent_email

links_to_process = [
    f'https://naijafap.com/altegurrl-videos/{i}/' for i in range(1, 64)
]

processed_links = []

def process_link(link):
    """
    Processes a single user to get ticket information and send an email.
    Each call to this function runs in its own thread with its own browser instance.
    """
    print(f"[{link}] Starting processing...")
    
    # We remove the hardcoded executable_path so Selenium 4.6+ will use 
    # its built-in Selenium Manager to automatically download the correct 
    # chromedriver that matches your installed Chrome version (148.x)
    driver = webdriver.Chrome()
    
    try:
        driver.get(link)

        # wait until video elements are present, or timeout
        try:
            videos = WebDriverWait(driver, 10).until(
                EC.presence_of_all_elements_located((By.CLASS_NAME, 'wp-video-shortcode'))
            )
            for video in videos:
                src = video.get_attribute("src")
                if src:
                    processed_links.append(src)
                    print(f"[{link}] Found video src: {src}")
        except Exception as e:
            print(f"[{link}] No videos found or timed out.")

    finally:
        print(f"[{link}] Finished processing. Closing browser.")
        driver.quit()

def process_users_list(users):
    """
    Processes a list of users concurrently and returns a list of users that failed.
    """
    failed_users = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
        future_to_user = {executor.submit(process_link, user): user for user in users}
        for future in concurrent.futures.as_completed(future_to_user):
            user = future_to_user[future]
            try:
                result = future.result()
                print(result)
            except Exception as exc:
                print(f'[{user}] generated an exception: {exc}')
                failed_users.append(user)

    # Write unique links to links.txt
    existing_links = set()
    if os.path.exists('links.txt'):
        with open('links.txt', 'r') as f:
            existing_links = set(line.strip() for line in f if line.strip())
            
    new_links = []
    for lnk in processed_links:
        if lnk not in existing_links:
            new_links.append(lnk)
            existing_links.add(lnk)
            
    if new_links:
        with open('links.txt', 'a') as f:
            for lnk in new_links:
                f.write(lnk + '\n')
        print(f"Appended {len(new_links)} new links to links.txt")

    return failed_users

def start():
    """
    Main entry point for the script.
    Processes a list of users concurrently, with a retry mechanism for failed users.
    """
    print(f"Starting concurrent processing for {len(links_to_process)} users...")
    failed_once = process_users_list(links_to_process)
    
    if failed_once:
        print(f"\nRetrying {len(failed_once)} failed users...")
        failed_twice = process_users_list(failed_once)
        
        if failed_twice:
            print(f"\nRetrying {len(failed_twice)} failed users...")
            failed_thrice = process_users_list(failed_thrice)
            if failed_thrice:
                print("\nAborting processing for the following users after second failure:")
                for user in failed_thrice:
                    print(f"- {user}")
                
    print("\nAll processing attempts are complete.")

def test():
    process_link(links_to_process[0])

if __name__ == "__main__":
    start()