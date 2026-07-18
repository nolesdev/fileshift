import os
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
