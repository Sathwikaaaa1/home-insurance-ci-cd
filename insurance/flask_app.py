from flask import Flask, g, jsonify
from sqlalchemy.exc import IntegrityError

from insurance.config import get_session_factory
from insurance.repositories import RegistrationRepository
from insurance.routes import registration_bp
from insurance.services import RegistrationService

def create_app(database_url: str | None = None, session_factory = None,) -> Flask:
    #lets us pass whichever database is required
    app = Flask(__name__)
    if session_factory is None:
        session_factory = get_session_factory(database_url)

    @app.before_request
    def start_request():
        g.session = session_factory()
        g.registration_service = RegistrationService(
            RegistrationRepository(g.session)
        )

    @app.teardown_request
    def close_session(error):
        session = g.pop("session", None)
        if session is not None:
            session.close()

    @app.errorhandler(LookupError)
    def handle_not_found(error):
        return jsonify({"message": str(error)}), 404

    

    @app.errorhandler(IntegrityError)
    def handle_integrity_error(error):
        if "session" in g:
            g.session.rollback()
        return jsonify({"message": "Resource already exists or violates constraints"}), 409

    app.register_blueprint(registration_bp)
    return app