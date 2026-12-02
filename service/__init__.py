"""
Service Package
"""
from flask import Flask
from flask_cors import CORS
from flask_talisman import Talisman

app = Flask(__name__)

# Security headers: CSP, X-Frame-Options, X-Content-Type-Options, HSTS, ...
# force_https is disabled because TLS is terminated by the OpenShift route.
Talisman(app, force_https=False, frame_options="DENY")

# CORS policies: the storefront and the CI smoke tests call this API
CORS(app, resources={r"/*": {"origins": "*"}})

# This must be imported after the Flask app is created
from service import routes               # pylint: disable=wrong-import-position,cyclic-import
from service.common import log_handlers  # pylint: disable=wrong-import-position

log_handlers.init_logging(app, "gunicorn.error")

app.logger.info(70 * "*")
app.logger.info("  S E R V I C E   R U N N I N G  ".center(70, "*"))
app.logger.info(70 * "*")
