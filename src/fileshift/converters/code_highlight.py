from pygments import highlight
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
