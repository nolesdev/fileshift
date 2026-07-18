import time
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
