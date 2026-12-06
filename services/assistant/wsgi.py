from assistant_service.app import create_app
from relowisa_shared.http import REGISTRY
from relowisa_shared.security.signing import require_internal_secret
from relowisa_shared.service.activity_link import remote_reporter, start_capture

require_internal_secret()
start_capture("assistant", remote_reporter(REGISTRY, "assistant"))
app = create_app()
application = app
