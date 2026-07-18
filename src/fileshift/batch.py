import os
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
