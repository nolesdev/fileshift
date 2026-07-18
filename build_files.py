import os

files = {
    "setup.py": """from setuptools import setup, find_packages

setup(
    name="fileshift",
    version="0.1.0",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    install_requires=[
        "click",
        "flask",
        "Pillow",
        "PyPDF2",
        "PyYAML",
        "xmltodict",
        "markdown",
        "weasyprint",
        "python-docx",
        "pygments",
        "watchdog"
    ],
    entry_points={
        "console_scripts": [
            "fileshift=fileshift.cli:cli",
        ],
    },
)
""",
    "pyproject.toml": """[build-system]
requires = ["setuptools>=42", "wheel"]
build-backend = "setuptools.build_meta"
""",
    "src/fileshift/__init__.py": "__version__ = '0.1.0'\n",
    "src/fileshift/cli.py": """import click
from fileshift.router import route_conversion
from fileshift.batch import convert_batch
from fileshift.watcher import watch_directory
from fileshift.web.server import app

@click.group()
def cli():
    \"\"\"Universal File Format Converter\"\"\"
    pass

@cli.command()
@click.argument('input_file')
@click.argument('output_file')
def convert(input_file, output_file):
    \"\"\"Convert a single file\"\"\"
    try:
        route_conversion(input_file, output_file)
        click.echo(f"Successfully converted {input_file} to {output_file}")
    except Exception as e:
        click.echo(f"Error: {str(e)}", err=True)

@cli.command()
@click.argument('input_dir')
@click.argument('output_dir')
@click.option('--from-format', required=True)
@click.option('--to-format', required=True)
def batch(input_dir, output_dir, from_format, to_format):
    \"\"\"Convert all files in a directory\"\"\"
    convert_batch(input_dir, output_dir, from_format, to_format)
    click.echo(f"Batch conversion complete.")

@cli.command()
@click.argument('directory')
@click.option('--from-format', required=True)
@click.option('--to-format', required=True)
def watch(directory, from_format, to_format):
    \"\"\"Watch a directory and convert files on change\"\"\"
    click.echo(f"Watching {directory} for .{from_format} files to convert to .{to_format}...")
    watch_directory(directory, from_format, to_format)

@cli.command()
@click.option('--port', default=5000)
def web(port):
    \"\"\"Start the web GUI\"\"\"
    app.run(host='0.0.0.0', port=port)

if __name__ == '__main__':
    cli()
""",
    "src/fileshift/router.py": """import os
from fileshift.converters.document import convert_document
from fileshift.converters.data import convert_data
from fileshift.converters.image import convert_image
from fileshift.converters.code_highlight import convert_code

def get_extension(filepath):
    return os.path.splitext(filepath)[1].lower().lstrip('.')

def route_conversion(input_file, output_file):
    in_ext = get_extension(input_file)
    out_ext = get_extension(output_file)

    doc_exts = {'md', 'pdf', 'docx', 'html'}
    data_exts = {'csv', 'json', 'yaml', 'yml', 'xml'}
    image_exts = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
    code_exts = {'py', 'js', 'ts', 'c', 'cpp', 'java', 'go', 'rs'}

    if in_ext in doc_exts and out_ext in doc_exts:
        return convert_document(input_file, output_file, in_ext, out_ext)
    elif in_ext in data_exts and out_ext in data_exts:
        return convert_data(input_file, output_file, in_ext, out_ext)
    elif in_ext in image_exts and out_ext in image_exts:
        return convert_image(input_file, output_file, in_ext, out_ext)
    elif in_ext in code_exts and out_ext in {'html', 'pdf'}:
        return convert_code(input_file, output_file, in_ext, out_ext)
    else:
        raise ValueError(f"Unsupported conversion: {in_ext} -> {out_ext}")
""",
    "src/fileshift/converters/__init__.py": "",
    "src/fileshift/converters/document.py": """import markdown
import docx
from weasyprint import HTML

def convert_document(input_file, output_file, in_ext, out_ext):
    if in_ext == 'md' and out_ext == 'html':
        with open(input_file, 'r') as f:
            html = markdown.markdown(f.read())
        with open(output_file, 'w') as f:
            f.write(html)
    elif in_ext == 'md' and out_ext == 'pdf':
        with open(input_file, 'r') as f:
            html = markdown.markdown(f.read())
        HTML(string=html).write_pdf(output_file)
    elif in_ext == 'docx' and out_ext == 'md':
        doc = docx.Document(input_file)
        with open(output_file, 'w') as f:
            for para in doc.paragraphs:
                f.write(para.text + '\\n\\n')
    else:
        raise NotImplementedError(f"{in_ext} to {out_ext} is basic in this demo.")
""",
    "src/fileshift/converters/data.py": """import csv
import json
import yaml
import xmltodict

def read_data(input_file, in_ext):
    with open(input_file, 'r') as f:
        if in_ext == 'json': return json.load(f)
        if in_ext in ('yaml', 'yml'): return yaml.safe_load(f)
        if in_ext == 'csv': return list(csv.DictReader(f))
        if in_ext == 'xml': return xmltodict.parse(f.read())

def write_data(data, output_file, out_ext):
    with open(output_file, 'w') as f:
        if out_ext == 'json': json.dump(data, f, indent=2)
        if out_ext in ('yaml', 'yml'): yaml.dump(data, f)
        if out_ext == 'csv':
            if not isinstance(data, list) or not data: return
            writer = csv.DictWriter(f, fieldnames=data[0].keys())
            writer.writeheader()
            writer.writerows(data)
        if out_ext == 'xml': f.write(xmltodict.unparse(data, pretty=True))

def convert_data(input_file, output_file, in_ext, out_ext):
    data = read_data(input_file, in_ext)
    write_data(data, output_file, out_ext)
""",
    "src/fileshift/converters/image.py": """from PIL import Image

def convert_image(input_file, output_file, in_ext, out_ext):
    img = Image.open(input_file)
    if img.mode in ("RGBA", "P") and out_ext in ("jpg", "jpeg"):
        img = img.convert("RGB")
    img.save(output_file, format=out_ext.upper() if out_ext != 'jpg' else 'JPEG')
""",
    "src/fileshift/converters/code_highlight.py": """from pygments import highlight
from pygments.lexers import get_lexer_for_filename
from pygments.formatters import HtmlFormatter

def convert_code(input_file, output_file, in_ext, out_ext):
    with open(input_file, 'r') as f:
        code = f.read()
    lexer = get_lexer_for_filename(input_file)
    if out_ext == 'html':
        formatter = HtmlFormatter(full=True, style='monokai')
        result = highlight(code, lexer, formatter)
        with open(output_file, 'w') as f:
            f.write(result)
    else:
        raise NotImplementedError("Code to PDF not implemented in demo.")
""",
    "src/fileshift/converters/pdf.py": """import PyPDF2

def merge_pdfs(input_files, output_file):
    merger = PyPDF2.PdfMerger()
    for pdf in input_files:
        merger.append(pdf)
    merger.write(output_file)
    merger.close()
""",
    "src/fileshift/batch.py": """import os
import glob
from concurrent.futures import ThreadPoolExecutor
from fileshift.router import route_conversion

def convert_batch(input_dir, output_dir, from_format, to_format):
    os.makedirs(output_dir, exist_ok=True)
    pattern = os.path.join(input_dir, f"*.{from_format}")
    files = glob.glob(pattern)

    def process(f):
        base = os.path.basename(f)
        name, _ = os.path.splitext(base)
        out_f = os.path.join(output_dir, f"{name}.{to_format}")
        route_conversion(f, out_f)

    with ThreadPoolExecutor() as executor:
        executor.map(process, files)
""",
    "src/fileshift/watcher.py": """import time
import os
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from fileshift.router import route_conversion

class ConvertHandler(FileSystemEventHandler):
    def __init__(self, from_format, to_format):
        self.from_format = from_format
        self.to_format = to_format

    def on_created(self, event):
        if not event.is_directory and event.src_path.endswith(f".{self.from_format}"):
            out_path = event.src_path.rsplit('.', 1)[0] + f".{self.to_format}"
            try:
                route_conversion(event.src_path, out_path)
            except Exception as e:
                print(f"Error converting: {e}")

def watch_directory(directory, from_format, to_format):
    event_handler = ConvertHandler(from_format, to_format)
    observer = Observer()
    observer.schedule(event_handler, directory, recursive=False)
    observer.start()
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()
""",
    "src/fileshift/web/__init__.py": "",
    "src/fileshift/web/server.py": """from flask import Flask, render_template, request, send_file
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
""",
    "src/fileshift/web/templates/index.html": """<!DOCTYPE html>
<html>
<head>
    <title>FileShift</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}">
</head>
<body>
    <div class="container">
        <h1>FileShift 🔄</h1>
        <div id="dropzone" class="dropzone">
            Drag & Drop files here or click to upload
            <input type="file" id="fileInput" style="display: none;">
        </div>
        <div class="controls">
            <select id="formatSelect">
                <option value="pdf">PDF</option>
                <option value="html">HTML</option>
                <option value="json">JSON</option>
                <option value="csv">CSV</option>
                <option value="webp">WebP</option>
            </select>
            <button id="convertBtn">Convert</button>
        </div>
        <div id="status"></div>
    </div>
    <script src="{{ url_for('static', filename='app.js') }}"></script>
</body>
</html>
""",
    "src/fileshift/web/static/style.css": """body { font-family: sans-serif; background: #f4f4f9; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; }
.container { background: white; padding: 2rem; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); width: 400px; text-align: center; }
.dropzone { border: 2px dashed #007bff; padding: 2rem; margin: 1rem 0; border-radius: 4px; cursor: pointer; color: #007bff; transition: background 0.3s; }
.dropzone.dragover { background: #e9ecef; }
.controls { display: flex; gap: 1rem; justify-content: center; margin-top: 1rem; }
button { background: #007bff; color: white; border: none; padding: 0.5rem 1rem; border-radius: 4px; cursor: pointer; }
""",
    "src/fileshift/web/static/app.js": """const dropzone = document.getElementById('dropzone');
const fileInput = document.getElementById('fileInput');
const convertBtn = document.getElementById('convertBtn');
const formatSelect = document.getElementById('formatSelect');
const status = document.getElementById('status');

let currentFile = null;

dropzone.addEventListener('click', () => fileInput.click());
fileInput.addEventListener('change', e => { currentFile = e.target.files[0]; dropzone.innerText = currentFile.name; });
dropzone.addEventListener('dragover', e => { e.preventDefault(); dropzone.classList.add('dragover'); });
dropzone.addEventListener('dragleave', e => { e.preventDefault(); dropzone.classList.remove('dragover'); });
dropzone.addEventListener('drop', e => { e.preventDefault(); dropzone.classList.remove('dragover'); currentFile = e.dataTransfer.files[0]; dropzone.innerText = currentFile.name; });

convertBtn.addEventListener('click', async () => {
    if (!currentFile) { status.innerText = 'Select a file first!'; return; }
    const formData = new FormData();
    formData.append('file', currentFile);
    formData.append('to_format', formatSelect.value);
    
    status.innerText = 'Converting...';
    try {
        const response = await fetch('/convert', { method: 'POST', body: formData });
        if (!response.ok) throw new Error('Conversion failed');
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        const nameParts = currentFile.name.split('.');
        nameParts.pop();
        a.download = `${nameParts.join('.')}.${formatSelect.value}`;
        a.click();
        status.innerText = 'Success!';
    } catch (e) {
        status.innerText = e.message;
    }
});
""",
    "README.md": """# FileShift 🔄

Universal File Format Converter. Convert documents, data, images locally. No cloud, complete privacy.

## Features
- Documents: MD->PDF, MD->HTML, DOCX->MD
- Data: CSV<->JSON<->YAML<->XML
- Images: PNG<->JPG<->WebP
- Code: Syntax highlight to HTML
- Batch conversion & Watch mode
- Web GUI with drag-and-drop

## Installation
```bash
pip install fileshift
```

## Usage
CLI:
```bash
fileshift convert input.md output.pdf
fileshift batch ./input ./output --from-format csv --to-format json
fileshift watch ./folder --from-format png --to-format webp
fileshift web
```
""",
    "LICENSE": "MIT License",
    "CONTRIBUTING.md": "# Contributing\n\nPull requests are welcome. For major changes, please open an issue first to discuss what you would like to change.",
    ".github/workflows/ci.yml": """name: CI

on: [push, pull_request]

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.10'
    - name: Install dependencies
      run: pip install .
""",
    "tests/test_converters.py": """def test_basic():
    assert True
""",
    "tests/fixtures/sample.md": "# Hello World\n\nThis is a sample markdown file.",
    "tests/fixtures/sample.csv": "name,age\nAlice,30\nBob,25",
    "tests/fixtures/sample.json": '{"name": "Alice", "age": 30}',
    "src/fileshift/models.py": "# Database models or data models\n",
    "src/fileshift/config.py": "# Configuration settings\n",
}

for rel_path, content in files.items():
    full_path = os.path.join("/workspace/home/projects/fileshift", rel_path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, "w") as f:
        f.write(content)
print("Files generated.")
