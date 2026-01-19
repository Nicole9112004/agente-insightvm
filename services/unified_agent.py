from services.insightvm_agent import InsightVMAgent
from services.openvas_agent import OpenVASAgent

class UnifiedAgent:

    def __init__(self):
        self.insightvm = InsightVMAgent()
        self.openvas = OpenVASAgent()

    def run(self):
        print("[AGENT] Iniciando agente unificado")

        insight_data = self.insightvm.run()
        openvas_data = self.openvas.run()

        unified = {
            "insightvm": insight_data,
            "openvas": openvas_data
        }

        print("[AGENT] Agente unificado finalizado")
        return unified
