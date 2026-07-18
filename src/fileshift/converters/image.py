from PIL import Image

def convert_image(input_file, output_file, in_ext, out_ext):
    img = Image.open(input_file)
    if img.mode in ("RGBA", "P") and out_ext in ("jpg", "jpeg"):
        img = img.convert("RGB")
    img.save(output_file, format=out_ext.upper() if out_ext != 'jpg' else 'JPEG')
