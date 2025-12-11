from flask import Flask, render_template
from flask_cors import CORS
from config import Config

app = Flask(__name__)
app.config.from_object(Config)
Config.init_app(app)
CORS(app)

from routes.upload_routes import upload_bp
from routes.editor_routes import editor_bp
from routes.replace_routes import replace_bp
from routes.format_routes import format_bp
from routes.export_routes import export_bp

app.register_blueprint(upload_bp, url_prefix='/api/upload')
app.register_blueprint(editor_bp, url_prefix='/api/editor')
app.register_blueprint(replace_bp, url_prefix='/api/replace')
app.register_blueprint(format_bp, url_prefix='/api/format')
app.register_blueprint(export_bp, url_prefix='/api/export')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/editor')
def editor():
    return render_template('editor.html')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
