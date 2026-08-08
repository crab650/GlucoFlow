from pathlib import Path

from flask import Flask, render_template

from . import auth, web
from .config import configure_app
from .db import init_db, register_database
from .security import csrf_token
from .i18n import LANGUAGES, get_language, translate


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    configure_app(app, Path(app.instance_path))
    if test_config:
        app.config.update(test_config)
    register_database(app)
    app.register_blueprint(auth.bp)
    app.register_blueprint(web.bp)
    app.jinja_env.globals["csrf_token"] = csrf_token
    app.jinja_env.globals["t"] = translate

    @app.context_processor
    def inject_layout_data():
        return {"app_version": "0.2.0", "languages": LANGUAGES, "current_language": get_language()}

    @app.errorhandler(400)
    @app.errorhandler(404)
    @app.errorhandler(500)
    def error_page(error):
        code = getattr(error, "code", 500)
        return render_template("error.html", code=code, message=getattr(error, "description", translate("unexpected"))), code

    with app.app_context():
        init_db()
    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5111, debug=True)
