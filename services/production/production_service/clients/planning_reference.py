class PlanningReference:

    def __init__(self, client):
        self.client = client

    def version(self):
        found = self.client.get_json("/internal/reference/version") or {}
        return str(found.get("version") or "")

    def data(self):
        return self.client.get_json("/internal/reference/data") or {}
