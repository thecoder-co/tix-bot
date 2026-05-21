import os
import io
import asyncio
import aiohttp
import modal
from telethon import TelegramClient
from telethon.sessions import StringSession
from telethon.tl.types import DocumentAttributeVideo

# --- CONFIGURATION & IMAGE SETUP ---
API_ID = 2040
API_HASH = 'b18441a1ff607e10a989891a5462e627'
DEVICE_MODEL = 'Desktop'
SYSTEM_VERSION = 'Windows 10'
APP_VERSION = '4.16.8 x64'

CHANNEL = '@sephyvids'

# Tell Modal what dependencies to install in the cloud container image
image = modal.Image.debian_slim().pip_install("telethon", "aiohttp")
app = modal.App("telegram-video-pipe", image=image)

async def upload_from_url(client, session, url):
    try:
        async with session.get(url) as response:
            if response.status != 200:
                print(f"FAILED: {url} (Status {response.status})")
                return

            filename = url.split('/')[-1].split('?')[0] or 'video.mp4'
            print(f"FETCHING TO RAM IN CLOUD: {filename}")

            file_bytes = await response.read()
            file_size = len(file_bytes)
            
            print(f"UPLOADING TO TELEGRAM: {filename} ({file_size / 1024**2:.2f} MB)")

            memory_buffer = io.BytesIO(file_bytes)
            memory_buffer.name = filename 

            uploaded_file = await client.upload_file(
                file=memory_buffer,
                file_size=file_size
            )

            video_attributes = DocumentAttributeVideo(
                duration=0,
                w=0,
                h=0,
                supports_streaming=True
            )

            await client.send_file(
                CHANNEL,
                file=uploaded_file,
                caption=f"",
                attributes=[video_attributes],
                supports_streaming=True
            )
            print(f"SUCCESS: {filename}")
            
    except Exception as e:
        print(f"ERROR processing {url}: {e}")

# This tells Modal to run this function inside the containerized cloud cluster
@app.function(timeout=1800)
async def run_pipeline(urls: list, session_str: str):
    # Initialize the Telethon Client using the absolute Session String token
    client = TelegramClient(
        StringSession(session_str), 
        API_ID, 
        API_HASH,
        device_model=DEVICE_MODEL,
        system_version=SYSTEM_VERSION,
        app_version=APP_VERSION
    )
    
    async with client:
        async with aiohttp.ClientSession() as session:
            for url in urls:
                await upload_from_url(client, session, url)
                await asyncio.sleep(3)

# This is the local trigger entrypoint executed from your command line terminal
@app.local_entrypoint()
def main():
    if not os.path.exists('links.txt'):
        print("links.txt not found locally!")
        return

    with open('links.txt', 'r') as f:
        urls = [line.strip() for line in f if line.strip()]

    # Retrieve your copied StringSession token from your environment configuration
    session_str = "1BJWap1sBu8TxazWi9FAnlphx9LkctOTAGuO50W1i8Foi-ahRcyj7uhMZ_6eJg39B5UIm9EoV5PCfpOm3joqbf15o8JT34IKXSivA1SNrqWyHt1DKXYG-E9c0iVRZjYSbkI1y74wVTnfNmw8h3BprLCiz61HToq-ZWzvuuU-1I9G-n5oHPH6vZXsl1D_gvOwhDS6r8KqSixjhkrRwkCxn3WzNecwSrTGrDYUTJyGxf5D-A5omfLnOubtvqUZxAecbwIK9LIROv-1PEsfJHgNcWoxx4rIQXSHDcpcAhIe6S6nd3fHAy3TyLknJ9sjMxVP2zI5ukVMGSXHk4FgoHj9X5kGrWKUKrSc="
    if not session_str:
        print("CRITICAL: TELEGRAM_SESSION_STRING environment variable is missing!")
        return

    # Trigger execution from your terminal directly to Modal's servers
    run_pipeline.remote(urls, session_str)