from activity_service.app import create_app
from relowisa_shared.security.signing import require_internal_secret

require_internal_secret()
app = create_app(with_capture=True)
application = app
