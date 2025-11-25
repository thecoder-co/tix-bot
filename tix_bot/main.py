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

users_to_process = [
    # UserData('Idunnuoluwa', 'Abimbola', 'abimbsthefirst@gmail.com', '8014382554', 'buffaloservicesng@gmail.com'),
# UserData('Chiamaka', 'Ibeh', 'ibehchiamaka60@gmail.com', '8014382554','buffaloservicesng@gmail.com'),
UserData('Idunnuoluwa', 'Abimbola', 'idunnu.ab@gmail.com', '8014382554','buffaloservicesng@gmail.com'),
UserData('Idunnuoluwa', 'Abimbola', 'thecoder.co@gmail.com', '8014382554','buffaloservicesng@gmail.com'),
UserData('Idunnuoluwa', 'Abimbola', 'idunnuoluwa.ab@gmail.com', '8014382554','buffaloservicesng@gmail.com'),
UserData('Harrison', 'Harrison', 'harrisonandharrisons@gmail.com','8116603879','buffaloservicesng@gmail.com'),
#
UserData('Wale', 'Atekoja', 'waleatekoja@gmail.com','8116603879', 'abimbsthefirst@gmail.com'),
UserData('Comm', 'Express', 'commxpressng@gmail.com','8116603879','abimbsthefirst@gmail.com'),
UserData('Thegood', 'Guys41', 'thegoodguys4500@gmail.com','8116603879','abimbsthefirst@gmail.com'),
UserData('Badderdash', 'Crypto', 'badderdash.crypto@gmail.com','8116603879','abimbsthefirst@gmail.com'),
#
UserData('Buffalo', 'Services', 'buffaloservicesng@gmail.com','8116603879','ebiamgbare@gmail.com'),
UserData('Afterdark', 'Editing', 'afterdarkeditingagency@gmail.com','8116603879','ebiamgbare@gmail.com'),
UserData('Thegood',  'Guys45' ,'thegoodguys4100@gmail.com','8116603879','ebiamgbare@gmail.com'),
UserData('Qarr', 'Hub', 'qarrhub@gmail.com','8116603879','ebiamgbare@gmail.com'),
#
UserData('Simple', 'Shelfs', 'simpleshelfs@gmail.com','8116603879','eric.bolade@gmail.com'),
UserData('Nwosu', 'Victor' , 'vhiktornwosu@gmail.com ','8116603879','eric.bolade@gmail.com'),
UserData('Ikenna',  'Victor' , 'vico5eth@gmail.com ','8116603879','eric.bolade@gmail.com'),
UserData('Thanos', 'Nwosu', 'nwosuvictor256@gmail.com','8116603879','eric.bolade@gmail.com'),
    ]

def process_user(user):
    """
    Processes a single user to get ticket information and send an email.
    Each call to this function runs in its own thread with its own browser instance.
    """
    print(f"[{user.email}] Starting processing...")
    service = Service(executable_path='tix_bot/chromedriver')
    driver = webdriver.Chrome(service=service)
    
    try:
        driver.get('https://tix.africa/discover/plan-enterprise')

        #wait until get a ticket
        WebDriverWait(driver, 5).until(
            EC.presence_of_element_located((By.PARTIAL_LINK_TEXT, 'Get a Ticket'))
        )

        #click get a ticket
        link = driver.find_element(By.PARTIAL_LINK_TEXT, 'Get a Ticket')
        link.click()


        WebDriverWait(driver, 5).until(
            EC.presence_of_element_located((By.CLASS_NAME, 'checkout-ticket_selector'))
        )

        dropdown_element = driver.find_element(By.CLASS_NAME, "checkout-ticket_selector")
        select = Select(dropdown_element)

        select.select_by_index(1)

        time.sleep(5)

        #click Continue
        continue_link = driver.find_element(By.CLASS_NAME, 'checkout-cta')
        continue_link.click()
        
        #input user details
        input_element = driver.find_element(By.ID, "buyerFirstName") # search for element By. class name, id, uid...
        input_element.clear() # clear input
        input_element.send_keys(user.first_name) # input into element
        
        input_element = driver.find_element(By.ID, "buyerLastName") # search for element By. class name, id, uid...
        input_element.clear() # clear input
        input_element.send_keys(user.last_name) # input into element
        
        input_element = driver.find_element(By.ID, "buyerEmail") # search for element By. class name, id, uid...
        input_element.clear() # clear input
        input_element.send_keys(user.email) # input into element
        
        input_element = driver.find_element(By.ID, "confirmBuyerEmail") # search for element By. class name, id, uid...
        input_element.clear() # clear input
        input_element.send_keys(user.email) # input into element
        
        input_element = driver.find_element(By.ID, "buyerPhoneNumber") # search for element By. class name, id, uid...
        input_element.clear() # clear input
        input_element.send_keys(user.phone) # input into element

        #click Continue
        continue_link = driver.find_element(By.CLASS_NAME, 'checkout-cta')
        continue_link.click()
        
        #click Continue
        continue_link = driver.find_element(By.ID, 'tix-terms')
        continue_link.click()
        time.sleep(5)

        #click Continue
        continue_link = driver.find_element(By.CLASS_NAME, 'checkout-cta')
        continue_link.click()

        # The iframe is loaded dynamically after the last click.
        # Instead of fixed sleeps, we'll use an explicit wait for the iframe to appear.
        # The ID "inline-checkout-rXKtG" looks dynamic, so we'll use a more stable selector.
        # A CSS selector that looks for an iframe whose ID *starts with* "inline-checkout" is more robust.
        
        print("Waiting for payment iframe to load...")
        
        # Use a more reliable locator for the iframe
        iframe_locator = (By.CSS_SELECTOR, "iframe[id^='inline-checkout']")
        
        # Wait for the iframe to be available and switch to it in one step
        WebDriverWait(driver, 20).until(
            EC.frame_to_be_available_and_switch_to_it(iframe_locator)
        )
        print("Successfully switched to the payment iframe.")

        # Now inside the iframe, wait for the 'Bank Transfer' button to be clickable
        bank_transfer_locator = (By.CSS_SELECTOR, "[data-testid='nav-item-bank_transfer']")
        bank_transfer_link = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable(bank_transfer_locator)
        )
        bank_transfer_link.click()
        print("Clicked 'Bank Transfer' button.")

        # Wait for the bank details to become visible and extract them
        bank_name_locator = (By.CSS_SELECTOR, "[data-testid='managed-account-bank']")
        bank_name_element = WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located(bank_name_locator)
        )
        bank_name = bank_name_element.text
        print(f"Bank Name: {bank_name}")
        
        bank_account_locator = (By.CSS_SELECTOR, "[data-testid='managed-account-number']")
        bank_account_element = WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located(bank_account_locator)
        )
        bank_account = bank_account_element.text
        print(f"Account Number: {bank_account}")
        
        amount_locator = (By.CSS_SELECTOR, "[data-testid='amount-due']")
        amount_element = WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located(amount_locator)
        )
        amount = amount_element.text
        print(f"Amount: {amount}")
        
        print(f"[{user.email}] Details found: Bank={bank_name}, Account={bank_account}, Amount={amount}")

        email_body = f"""
        <h1>Ticket Transfer Details for {user.first_name} {user.last_name} @ {user.email}</h1>
        <p>Please make a transfer to the following account to complete your purchase:</p>
        <ul>
            <li><strong>Bank:</strong> {bank_name}</li>
            <li><strong>Account Number:</strong> {bank_account}</li>
            <li><strong>Amount:</strong> {amount}</li>
        </ul>
        <p>Thank you!</p>
        """

        print(f"[{user.sent_email}] Sending payment details...")
        
        send_details(user.sent_email, email_body)
        
        return f"Successfully processed {user.email}"

    finally:
        print(f"[{user.email}] Finished processing. Closing browser.")
        driver.quit()

def process_users_list(users):
    """
    Processes a list of users concurrently and returns a list of users that failed.
    """
    failed_users = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
        future_to_user = {executor.submit(process_user, user): user for user in users}
        for future in concurrent.futures.as_completed(future_to_user):
            user = future_to_user[future]
            try:
                result = future.result()
                print(result)
            except Exception as exc:
                print(f'[{user.email}] generated an exception: {exc}')
                failed_users.append(user)
    return failed_users

def start():
    """
    Main entry point for the script.
    Processes a list of users concurrently, with a retry mechanism for failed users.
    """
    print(f"Starting concurrent processing for {len(users_to_process)} users...")
    failed_once = process_users_list(users_to_process)
    
    if failed_once:
        print(f"\nRetrying {len(failed_once)} failed users...")
        failed_twice = process_users_list(failed_once)
        
        if failed_twice:
            print(f"\nRetrying {len(failed_twice)} failed users...")
            failed_thrice = process_users_list(failed_thrice)
            if failed_thrice:
                print("\nAborting processing for the following users after second failure:")
                for user in failed_thrice:
                    print(f"- {user.email} - {user.sent_email}")
                
    print("\nAll processing attempts are complete.")

def test():
    process_user(users_to_process[0])

if __name__ == "__main__":
    start()