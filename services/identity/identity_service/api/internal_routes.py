from relowisa_shared.service.internal import body, reply


class InternalRoutes:

    def __init__(self, principals, policies):
        self.principals = principals
        self.policies = policies

    def register(self, app):
        app.route("/internal/principal", "POST", self.principal)
        app.route("/internal/policy", "GET", self.policy)

    def principal(self):
        question = body()
        return reply(self.principals.resolve(question).to_dict())

    def policy(self):
        return reply(self.policies.snapshot_data())
