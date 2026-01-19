import requests
from config.insightvm_config import INSIGHTVM_BASE_URL, HEADERS

class InsightVMClient:

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(HEADERS)

    def get(self, endpoint, params=None):
        url = f"{INSIGHTVM_BASE_URL}{endpoint}"
        r = self.session.get(url, params=params, timeout=30)

        if r.status_code != 200:
            raise Exception(f"HTTP {r.status_code} -> {r.text}")

        return r.json()
