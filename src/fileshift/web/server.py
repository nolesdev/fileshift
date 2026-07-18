from flask import Flask, render_template, request, send_file
import os
import tempfile
from fileshift.router import route_conversion
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = tempfile.gettempdir()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/convert', methods=['POST'])
def convert():
    if 'file' not in request.files:
        return "No file", 400
    file = request.files['file']
    to_format = request.form.get('to_format')
    if not to_format:
        return "Missing format", 400

    filename = secure_filename(file.filename)
    in_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(in_path)

    name, _ = os.path.splitext(filename)
    out_filename = f"{name}.{to_format}"
    out_path = os.path.join(app.config['UPLOAD_FOLDER'], out_filename)

    route_conversion(in_path, out_path)
    return send_file(out_path, as_attachment=True)
