from pymongo import MongoClient, ASCENDING
from app.config import settings

# Connect to MongoDB
client = MongoClient(
    settings.mongodb_url,
    serverSelectionTimeoutMS=5000
)

# Check database connection
client.admin.command("ping")

# Select database
database = client[settings.database_name]

# Select collections
users_collection = database["users"]
notes_collection = database["notes"]
study_packs_collection = database["study_packs"]

# Create indexes
users_collection.create_index(
    [("email", ASCENDING)],
    unique=True
)

notes_collection.create_index(
    [("user_id", ASCENDING)]
)

study_packs_collection.create_index(
    [("user_id", ASCENDING)]
)

print("MongoDB connected successfully!")