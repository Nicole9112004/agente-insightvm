from insightvm_client.insightvm_client import InsightVMClient

class InsightVMAgent:

    def __init__(self):
        self.client = InsightVMClient()

    def collect_assets(self):
        return self.client.get("/assets")

    def collect_vulnerabilities(self):
        return self.client.get("/vulnerabilities")

    def run(self):
        print("[INSIGHTVM] Recolectando datos")

        assets = self.collect_assets()
        vulns = self.collect_vulnerabilities()

        return {
            "assets": assets,
            "vulnerabilities": vulns
        }
