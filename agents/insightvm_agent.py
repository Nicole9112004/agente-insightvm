from __future__ import annotations

import logging
from typing import Optional

from clients.insightvm_client import InsightVMClient
from config.insightvm_config import load_insightvm_settings

log = logging.getLogger("agents.insightvm")


class InsightVMAgent:
    def __init__(self, client: Optional[InsightVMClient] = None) -> None:
        self.client = client

    def _ensure_client(self, timeout_override=None, verify_ssl_override=None) -> None:
        if self.client is None:
            settings = load_insightvm_settings(
                timeout_override=timeout_override,
                verify_ssl_override=verify_ssl_override,
            )
            self.client = InsightVMClient(settings=settings)

    def run(self, page_size: int = 200, timeout_override=None, verify_ssl_override=None) -> dict:
        log.info("Recolectando datos InsightVM")
        self._ensure_client(timeout_override, verify_ssl_override)

        data: dict = {}

        try:
            assets = list(self.client.get_paged("/assets", size=page_size))
            data["assets"] = {"resources": assets}
        except Exception as e:
            data["assets"] = {"error": str(e)}

        try:
            vulns = list(self.client.get_paged("/vulnerabilities", size=page_size))
            data["vulnerabilities"] = {"resources": vulns}
        except Exception as e:
            data["vulnerabilities"] = {"error": str(e)}

        return data
