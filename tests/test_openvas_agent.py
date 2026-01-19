from services.openvas_agent import OpenVASAgent

class DummyClient:
    def get_targets(self):
        return [1,2]

    def get_reports(self):
        return [3]

def test_openvas(monkeypatch):
    agent = OpenVASAgent()
    monkeypatch.setattr(agent, "client", DummyClient())

    data = agent.run()

    assert len(data["targets"]) == 2
