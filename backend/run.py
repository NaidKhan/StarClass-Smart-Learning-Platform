"""Development entry point. Run: python run.py"""
import os

from starclass import create_app
from starclass.extensions import db

app = create_app()

if __name__ == "__main__":
    with app.app_context():
        from starclass.seed import ensure_seed_data

        ensure_seed_data()
    port = int(os.getenv("PORT", "5050"))
    debug = os.getenv("FLASK_DEBUG", "0") == "1"
    app.run(host=os.getenv("HOST", "127.0.0.1"), port=port, debug=debug, use_reloader=debug)
