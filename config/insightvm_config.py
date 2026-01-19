import os
from dotenv import load_dotenv

load_dotenv()

INSIGHTVM_API_KEY = os.getenv("INSIGHTVM_API_KEY")
INSIGHTVM_BASE_URL = os.getenv("INSIGHTVM_BASE_URL")

HEADERS = {
    "X-Api-Key": INSIGHTVM_API_KEY,
    "Content-Type": "application/json"
}