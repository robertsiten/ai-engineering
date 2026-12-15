"""Render versioned estimation prompts from files on disk."""

from pathlib import Path
import re

from jinja2 import Environment, FileSystemLoader, StrictUndefined, TemplateNotFound

from app.schemas.estimation import EstimationRequest

PROMPTS_DIR = Path(__file__).resolve().parent
environment = Environment(
    loader=FileSystemLoader(PROMPTS_DIR),
    undefined=StrictUndefined,
    trim_blocks=True,
    lstrip_blocks=True,
    autoescape=False,
)


def render_estimation_prompt(request: EstimationRequest, version: str = "v1") -> tuple[str, str]:
    """Return separate system and user messages for a known prompt version."""
    if not re.fullmatch(r"v[1-9][0-9]*", version):
        raise ValueError(f"Unsupported estimation prompt version: {version}")
    context = request.model_dump(mode="json")
    context["version"] = version
    prefix = f"estimation/{version}"
    try:
        system = environment.get_template(f"{prefix}/system.j2").render(**context).strip()
        user = environment.get_template(f"{prefix}/user.j2").render(**context).strip()
    except TemplateNotFound as exc:
        raise ValueError(f"Unsupported estimation prompt version: {version}") from exc
    return system, user
