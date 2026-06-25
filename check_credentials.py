import os
from dotenv import load_dotenv
from google.oauth2 import service_account
from google.auth.transport.requests import Request

load_dotenv()

CREDENTIALS_FILE = os.getenv("CREDENTIALS_FILE")

creds = service_account.Credentials.from_service_account_file(
    CREDENTIALS_FILE,
    scopes=["https://www.googleapis.com/auth/cloud-platform"]
)

creds.refresh(Request())

print("Access token:", creds.token[:20])
