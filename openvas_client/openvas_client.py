from config.openvas_config import OPENVAS_HOST, OPENVAS_USER, OPENVAS_PASSWORD

class OpenVASClient:

    def __init__(self):
        self.host = OPENVAS_HOST
        self.user = OPENVAS_USER
        self.password = OPENVAS_PASSWORD

    def get_targets(self):
        return ["target1", "target2"]

    def get_reports(self):
        return ["report1"]
