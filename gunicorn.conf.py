import os

bind = "0.0.0.0:" + os.environ.get("PORT", "8000")
workers = 1
threads = int(os.environ.get("RELOWISA_THREADS", "8"))
timeout = 600
graceful_timeout = 30
limit_request_field_size = 65536
