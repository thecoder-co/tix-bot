# Tix.africa Mass Ticket Bot

This is a Selenium-based Python project to automate the process of acquiring ticket payment details in bulk from [tix.africa](https://tix.africa).

The primary goal is to navigate to the checkout page for an event, fill in user details, and extract the bank transfer payment information for a large number of users concurrently.

## How It Works

The script uses a `ThreadPoolExecutor` to run multiple Selenium browser instances in parallel, one for each user defined in `tix_bot/main.py`.

For each user, the bot performs the following actions:
1.  Navigates to the event page on tix.africa.
2.  Selects one ticket and proceeds to checkout.
3.  Fills out the buyer's information (name, email, phone number).
4.  Navigates to the payment selection screen.
5.  Waits for the payment provider's iframe to load.
6.  Selects the "Bank Transfer" payment option.
7.  Extracts the bank name, account number, and total amount due.
8.  Sends an email containing these payment details to a designated recipient using MailerJet.

The script includes a retry mechanism to re-process any users that fail during the initial run.

## Configuration

This project uses MailerJet to send emails. Create a `config.env` file in the root directory and add your API keys:

```env
MAILERJET_API_KEY="your_mailerjet_api_key"
MAILERJET_SECRET_KEY="your_mailerjet_secret_key"
```

## Usage

This project uses `uv` for package management.

1.  **Install `uv`:**
    ```bash
    pip install uv
    ```

2.  **Create a virtual environment and install dependencies:**
    ```bash
    uv venv
    uv pip install -r requirements.txt
    ```

3.  **Activate the virtual environment:**
    ```bash
    source .venv/bin/activate
    ```

4.  **Run the bot:**
    ```bash
    python tix_bot/main.py
    ```
