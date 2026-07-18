import csv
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
