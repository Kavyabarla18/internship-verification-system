from dotenv import load_dotenv
load_dotenv(override=True)
from app.agent import chat
try:
    print("CONNECTED:", chat([{"role": "user", "content": "Say hello in Telugu."}]))
except Exception as e:
    print("ERROR:", type(e).__name__, e)
