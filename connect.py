from astrapy import DataAPIClient
import os
from dotenv import load_dotenv

load_dotenv()


# Initialize the client
client = DataAPIClient(os.getenv("ASTRA_DB_APPLICATION_TOKEN"))
db = client.get_database_by_api_endpoint(
  "https://981dadba-a764-4065-84e0-432a1d41eaa9-us-east1.apps.astra.datastax.com",
    keyspace="search",
)
      
print(f"Connected to Astra DB: {db.list_collection_names()}")