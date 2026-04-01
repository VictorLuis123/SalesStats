from google.oauth2 import service_account
from google.auth.transport.requests import Request

creds = service_account.Credentials.from_service_account_file(
    "glowing-arcadia-485521-k3-dbdd7853fb7f.json",
    scopes=["https://www.googleapis.com/auth/cloud-platform"]
)

creds.refresh(Request())

print("Access token:", creds.token[:20])