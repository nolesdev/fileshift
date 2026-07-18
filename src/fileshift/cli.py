import click
from fileshift.router import route_conversion
from fileshift.batch import convert_batch
from fileshift.watcher import watch_directory
from fileshift.web.server import app

@click.group()
def cli():
    """Universal File Format Converter"""
    pass

@cli.command()
@click.argument('input_file')
@click.argument('output_file')
def convert(input_file, output_file):
    """Convert a single file"""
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
    """Convert all files in a directory"""
    convert_batch(input_dir, output_dir, from_format, to_format)
    click.echo(f"Batch conversion complete.")

@cli.command()
@click.argument('directory')
@click.option('--from-format', required=True)
@click.option('--to-format', required=True)
def watch(directory, from_format, to_format):
    """Watch a directory and convert files on change"""
    click.echo(f"Watching {directory} for .{from_format} files to convert to .{to_format}...")
    watch_directory(directory, from_format, to_format)

@cli.command()
@click.option('--port', default=5000)
def web(port):
    """Start the web GUI"""
    app.run(host='0.0.0.0', port=port)

if __name__ == '__main__':
    cli()
