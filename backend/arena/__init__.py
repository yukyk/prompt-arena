import os

# TLS key logging writes session secrets that can decrypt traffic, including the visitor's
# X-API-Key. Never allow it in this process. Some antivirus tools (AVG) set it machine-wide, and
# uv's standalone Python on Windows crashes with "OPENSSL_Uplink: no OPENSSL_Applink" when
# ssl.create_default_context() tries to open that path.
os.environ.pop("SSLKEYLOGFILE", None)
