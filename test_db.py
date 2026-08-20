import urllib.parse
from pymongo import MongoClient
from pymongo.server_api import ServerApi

# 1. Put your raw password here exactly as set in Atlas
username = "codesmudit_db_user"
raw_password = "!PRZTke6rRgn@6K"  # e.g., "Pass#123@word"

# 2. Escape special characters
encoded_password = urllib.parse.quote_plus(raw_password)

# 3. Build the URI safely
MONGO_URI = f"mongodb+srv://{username}:{encoded_password}@farmer.wjbh2xe.mongodb.net/?retryWrites=true&w=majority&appName=farmer"

try:
    client = MongoClient(MONGO_URI, server_api=ServerApi('1'), serverSelectionTimeoutMS=5000)
    client.admin.command('ping')
    print(" Ping successful! Your MongoDB Atlas cluster is online and authenticated.")
except Exception as e:
    print(" Connection failed! Error details:")
    print(e)