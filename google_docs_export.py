from googleapiclient.discovery import build
from google.oauth2 import service_account
from config import Config
import datetime
def save_to_google_docs(analysis: str, code: str) -> None:
    creds = service_account.Credentials.from_service_account_file(
        Config.GOOGLE_SERVICE_ACCOUNT_FILE,
        scopes=["https://www.googleapis.com/auth/documents"]
    )
    service = build("docs", "v1", credentials=creds)

    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    content = (
        f"{'-' * 80}\n"
        f"Generated on: {timestamp}\n"
        f"{'-' * 80}\n\n"
        f"Code submitted for analysis:\n\n"
        f"{code}\n\n"
        f"{'-' * 80}\n\n"
        f"Analysis result:\n\n"
        f"{analysis}\n\n"
    )

    service.documents().batchUpdate(
        documentId=Config.GOOGLE_DOC_ID,
        body={"requests": [{"insertText": {"location": {"index": 1}, "text": content}}]}
    ).execute()
    print(f"Saved to: https://docs.google.com/document/d/{Config.GOOGLE_DOC_ID}")