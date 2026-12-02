from flask import Flask, jsonify

from .config import config_map
from .extensions import db, migrate, jwt
from .main import main_bp
from .auth import auth_bp
from .auth.models import User
from .anatomy.models import AnatomyEntry
from .anatomy.routes import anatomy_bp


def create_app(config_name):
    app = Flask(__name__)

    config_class = config_map.get(config_name)

    if config_class is None:
        raise ValueError(f"Invalid configuration name: {config_name}")

    app.config.from_object(config_class)

    if not app.config.get("SQLALCHEMY_DATABASE_URI"):
        raise ValueError("DATABASE_URL must be set for this environment")

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)

    @jwt.unauthorized_loader
    def missing_token_callback(reason):
        return jsonify({
            "code": "UNAUTHORIZED",
            "message": reason
        }), 401

    @jwt.invalid_token_loader
    def invalid_token_callback(reason):
        return jsonify({
            "code": "UNAUTHORIZED",
            "message": "Invalid or tampered token"
        }), 401

    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return jsonify({
            "code": "UNAUTHORIZED",
            "message": "Token has expired"
        }), 401

    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({
            "code": "VALIDATION_ERROR",
            "message": "Bad request"
        }), 400

    @app.errorhandler(401)
    def unauthorized(error):
        return jsonify({
            "code": "UNAUTHORIZED",
            "message": "Authentication required"
        }), 401

    @app.errorhandler(403)
    def forbidden(error):
        return jsonify({
            "code": "FORBIDDEN",
            "message": "Access forbidden"
        }), 403

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            "code": "NOT_FOUND",
            "message": "Resource not found"
        }), 404

    @app.errorhandler(405)
    def method_not_allowed(error):
        response = error.get_response()
        response.set_data(app.json.dumps({
            "code": "METHOD_NOT_ALLOWED",
            "message": "Method not allowed"
        }))
        response.content_type = "application/json"
        return response

    @app.errorhandler(409)
    def conflict(error):
        return jsonify({
            "code": "CONFLICT",
            "message": "Resource conflict"
        }), 409

    @app.errorhandler(500)
    def internal_server_error(error):
        db.session.rollback()
        return jsonify({
            "code": "INTERNAL_SERVER_ERROR",
            "message": "An unexpected server error occurred"
        }), 500

    @app.errorhandler(503)
    def service_unavailable(error):
        return jsonify({
            "code": "SERVICE_UNAVAILABLE",
            "message": "Service temporarily unavailable"
        }), 503

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(anatomy_bp)
    return app