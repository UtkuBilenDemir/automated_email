# src/templates.py
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape


def make_env(template_dir: Path) -> Environment:
    return Environment(
        loader=FileSystemLoader(str(template_dir)),
        autoescape=select_autoescape(enabled_extensions=("html", "xml")),
        undefined=StrictUndefined,  # fail fast if template references missing CSV columns
    )


def render_template(template_path: Path, context: dict) -> str:
    env = make_env(template_path.parent)
    template = env.get_template(template_path.name)
    return template.render(**context)
