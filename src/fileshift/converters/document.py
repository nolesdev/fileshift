import markdown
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
                f.write(para.text + '\n\n')
    else:
        raise NotImplementedError(f"{in_ext} to {out_ext} is basic in this demo.")
