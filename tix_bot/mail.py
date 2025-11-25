import os
from dotenv import load_dotenv
from mailjet_rest import Client

# Construct the absolute path to the config.env file
# This assumes mail.py is in 'tix_bot' and config.env is in the project root
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
dotenv_path = os.path.join(project_root, 'config.env')

# Load environment variables from the specified path
load_dotenv(dotenv_path=dotenv_path)

# Access the environment variables
api_key = os.getenv("MAILERJET_API_KEY")
secret_key = os.getenv("MAILERJET_SECRET_KEY")

def send_details(email, body_text):
    """
    Sends an email using the MailerJet API.

    Args:
        email (str): The recipient's email address.
        body_text (str): The HTML content for the email body.
    """
    if not api_key or not secret_key or "YOUR_API_KEY" in api_key:
        print("MailerJet API key or secret key not found or not updated. Please check your config.env file.")
        return

    mailjet = Client(auth=(api_key, secret_key), version='v3.1')
    
    data = {
      'Messages': [
        {
          "From": {
            # IMPORTANT: Replace this with a sender email address verified in your MailerJet account
            "Email": "qarrfutureme@idunnuoluwa.online",
            "Name": "Tix Bot"
          },
          "To": [
            {
              "Email": email,
            }
          ],
          "Subject": "Your Ticket Details from Tix Bot",
          "HTMLPart": body_text
        }
      ]
    }
    
    result = mailjet.send.create(data=data)
    
    if result.status_code == 200:
        print(f"Email successfully sent to {email}")
        print(f"Response: {result.json()}")
    else:
        print(f"Failed to send email to {email}. Status: {result.status_code}")
        print(f"Response: {result.json()}")

# Example of how to use the function.
# This block will only run when you execute `python -m tix_bot.mail` directly.
if __name__ == '__main__':
    # To test this function, replace the placeholder email with a real one.
    test_email = "idunnu.ab@gmail.com"
    test_body = "<h1>Test Email</h1><p>This is a test of the MailerJet sending function.</p>"
    
    print(f"Sending a test email to {test_email}...")
    send_details(test_email, test_body)
