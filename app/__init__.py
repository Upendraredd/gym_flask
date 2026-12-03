from flask import Flask
from flasgger import Swagger
from .models import db
from .routes import gym_bp

def create_app(config=None):
    app = Flask(__name__)
    app.config.from_object('app.config.Config')
    if config:
        app.config.update(config)

    db.init_app(app)

    swagger_template = {
        "swagger": "2.0",
        "info": {
            "title": "UPPI Gym API",
            "description": "API documentation",
            "version": "1.0.0"
        },
        "paths": {
            "/": {
                "get": {
                    "summary": "Gym API Index",
                    "responses": {"200": {"description": "Gym API Index"}}
                }
            },
            "/registered-members": {
                "get": {
                    "summary": "List registered members",
                    "responses": {"200": {"description": "List of members."}}
                }
            },
            "/register": {
                "post": {
                    "summary": "Register a new user",
                    "responses": {"201": {"description": "User registered."}}
                }
            },
            "/enroll": {
                "post": {
                    "summary": "Enroll a student with a trainer using names",
                    "responses": {"200": {"description": "Enrollment success."}}
                }
            },
            "/login": {
                "post": {
                    "summary": "User login and start session",
                    "responses": {"200": {"description": "Login success."}}
                }
            },
            "/logout": {
                "post": {
                    "summary": "User logout and close session",
                    "responses": {"200": {"description": "Logout success."}}
                }
            },
            "/today-logins": {
                "get": {
                    "summary": "Get list of users who logged in today",
                    "responses": {"200": {"description": "List of users logged in today."}}
                }
            },
            "/currently-login": {
                "get": {
                    "summary": "Get list of users currently checked in",
                    "responses": {"200": {"description": "List of currently logged in users."}}
                }
            }
        }
    }

    swagger_config = {
        "headers": [],
        "specs": [
            {
                "endpoint": "apispec_1",
                "route": "/apispec_1.json",
            }
        ],
        "static_url_path": "/flasgger_static",
        "swagger_ui": True,
        "specs_route": "/docs",
        "parse": False,
    }

    Swagger(app, config=swagger_config, template=swagger_template)
    app.register_blueprint(gym_bp)
    return app