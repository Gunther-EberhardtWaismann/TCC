from identity_service.app import create_app
from relowisa_shared.http import REGISTRY
from relowisa_shared.security.signing import require_internal_secret
from relowisa_shared.service.activity_link import remote_reporter, start_capture

require_internal_secret()
start_capture("identity", remote_reporter(REGISTRY, "identity"))
app = create_app()
application = app
