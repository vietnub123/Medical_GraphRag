import pytest

from medical_tools.registry import get_tool, has_tool, list_tools


EXPECTED_TOOLS = {
    "adjusted_body_weight",
    "bmi",
    "bsa",
    "cockcroft_gault",
    "ideal_body_weight",
}


def test_list_tools() -> None:
    tools = list_tools()

    assert set(tools) == EXPECTED_TOOLS
    assert tools == tuple(sorted(tools))


@pytest.mark.parametrize("tool_name", sorted(EXPECTED_TOOLS))
def test_has_tool_for_registered_tools(tool_name: str) -> None:
    assert has_tool(tool_name) is True


@pytest.mark.parametrize(
    "tool_name",
    [
        "unknown",
        "",
        "BMI",
        "crcl",
        "cockcroft",
    ],
)
def test_has_tool_for_unregistered_tools(tool_name: str) -> None:
    assert has_tool(tool_name) is False


def test_get_tool_returns_callable() -> None:
    tool = get_tool("bmi")

    assert callable(tool)
    assert tool.__name__ == "calculate_bmi"


@pytest.mark.parametrize("tool_name", sorted(EXPECTED_TOOLS))
def test_get_all_registered_tools(tool_name: str) -> None:
    tool = get_tool(tool_name)

    assert callable(tool)


def test_get_tool_rejects_unknown_tool() -> None:
    with pytest.raises(KeyError, match="Unknown medical tool"):
        get_tool("unknown")