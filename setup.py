from setuptools import setup, find_packages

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
