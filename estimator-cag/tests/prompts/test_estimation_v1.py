from app.prompts.loader import render_estimation_prompt
from app.schemas.estimation import DetailLevel, EstimationRequest, OutputFormat, ProjectType


def make_request(**overrides: object) -> EstimationRequest:
    data = {
        "description": "Build a booking portal for a chain of neighborhood repair shops.",
        "project_type": ProjectType.WEB_SAAS,
        "detail_level": DetailLevel.MEDIUM,
        "output_format": OutputFormat.LINE_ITEMS,
    }
    data.update(overrides)
    return EstimationRequest(**data)


def test_description_is_inside_user_block_verbatim() -> None:
    description = "A mobile app for bicycle rentals.\nInclude a map and payments."
    _, user = render_estimation_prompt(make_request(description=description))
    assert f"<project_description>\n{description}\n</project_description>" in user


def test_output_format_changes_system_instructions() -> None:
    table, _ = render_estimation_prompt(make_request(output_format=OutputFormat.PHASES_TABLE))
    narrative, _ = render_estimation_prompt(make_request(output_format=OutputFormat.NARRATIVE))
    assert "Output format: phases_table" in table
    assert "Output format: phases_table" not in narrative
    assert "Output format: narrative" in narrative


def test_detail_level_changes_system_instructions() -> None:
    detailed, _ = render_estimation_prompt(make_request(detail_level=DetailLevel.DETAILED))
    summary, _ = render_estimation_prompt(make_request(detail_level=DetailLevel.SUMMARY))
    instruction = "List assumptions for each phase"
    assert instruction in detailed
    assert instruction not in summary


def test_unknown_version_fails_explicitly() -> None:
    import pytest

    with pytest.raises(ValueError, match="Unsupported"):
        render_estimation_prompt(make_request(), version="v9")
