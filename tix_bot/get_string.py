import asyncio
from telethon import TelegramClient
from telethon.sessions import StringSession

# default values
API_ID = 2040
API_HASH = 'b18441a1ff607e10a989891a5462e627'

async def main():
    # 1. Load your existing file session
    client = TelegramClient('uploader_session', API_ID, API_HASH)
    
    print("Connecting to your local session database...")
    await client.connect()
    
    if not await client.is_user_authorized():
        print("Error: Local session file is not authorized. Run your local script first.")
        await client.disconnect()
        return

    # 2. Extract authorization metadata directly into a StringSession memory buffer
    # This forces the internal SQLite keys to serialize into an explicit string format
    string_session = StringSession()
    string_session.set_dc(client.session.dc_id, client.session.server_address, client.session.port)
    string_session.auth_key = client.session.auth_key
    
    session_string = string_session.save()
    
    print("\n" + "="*50)
    print("COPY THIS ENTIRE STRING (IT IS YOUR SESSION STRING):")
    print("="*50)
    print(session_string)
    print("="*50 + "\n")
    
    await client.disconnect()

if __name__ == '__main__':
    asyncio.run(main())