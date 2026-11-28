import os
import json

from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

CHAT_FOLDER = os.getenv("CHAT_FOLDER")




# load one chat. Returns None if 
def load_chat(path):
    try:
        with open(path, "r", encodding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading chat from {path}: {e}")
        return None


# List the saved chats, most recently used first
def list_chats():
    if not os.path.exists(CHAT_FOLDER):
        return []
    
    chats=[]

    for filename in os.listdir(CHAT_FOLDER):
        if not filename.endswith(".json"):
            continue

        path = os.path.join(CHAT_FOLDER, filename)
        data = load_chat(path)

        if data is None:
            print(f"skipped unreadable chat file: {filename}")
            continue

        chats.append({
            "filename": filename,
            "path": path,
            "summary": data.get("summary", "Untitled"),
            "timestamp": data.get("timestamp", datetime.fromtimestamp(os.path.getmtime(path)).isoformat()),
        })

    # Sort the chats by timestamp, most recent first
    chats.sort(key=lambda x: x["timestamp"], reverse=True)
    return chats

# save a chat. path = none means a brand new chat, so we create a new file name.
# Returns the path of the saved file
def save_chat(messages, path=None):
    if not os.path.exists(CHAT_FOLDER):
        os.makedirs(CHAT_FOLDER, exist_ok=True)

    if path is None:
        fileName = datetime.now().strftime("chat_%Y%m%d_%H%M%S")
        path = os.path.join(CHAT_FOLDER, f"{fileName}.json")

        data = {
            "title": messages[0]["content"][:40],
            "updated": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "messages": messages
        }
        # write to temporary file first, then replace the real file in one step
        tmp_path = os.path.join(CHAT_FOLDER, f"temp_{fileName}.json")
        with open(tmp_path, "w", encodding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        # finally rename the file in one step so the file is never empty
        os.replace(tmp_path, path)
        return path


