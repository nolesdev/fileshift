# FileShift 🔄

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
