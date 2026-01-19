from openvas_client.openvas_client import OpenVASClient

class OpenVASAgent:

    def __init__(self):
        self.client = OpenVASClient()

    def collect_targets(self):
        return self.client.get_targets()

    def collect_reports(self):
        return self.client.get_reports()

    def run(self):
        print("[OPENVAS] Recolectando datos")

        targets = self.collect_targets()
        reports = self.collect_reports()

        return {
            "targets": targets,
            "reports": reports
        }
