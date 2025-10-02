import os
import sys
from flask import Flask

# Ensure project root is on sys.path so imports like `import config` work when running src/app.py
ROOT = os.path.dirname(os.path.dirname(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from routes import routes as routes_bp
from config import Config

app = Flask(__name__)
app.config.from_object(Config)

app.register_blueprint(routes_bp)


if __name__ == '__main__':
    app.run(debug=True)