"""Offline checks for the type-along notebook: every commented cell must work once it is uncommented."""
import ast
import re
import subprocess
import sys
from pathlib import Path

import nbformat
import pytest
from langchain_core.messages import AIMessage
from test_notebook import ScriptedChain, wants

ROOT = Path(__file__).parent.parent
LIVE = ROOT / "travel_assistant_live.ipynb"
CODE = [c for c in nbformat.read(LIVE, as_version=4).cells if c.cell_type == "code"]
TYPED = [c.source for c in CODE if "type" in c.metadata.get("tags", [])]


def uncomment(source):
    """What Ctrl + / does in Colab when every line is a comment: remove one # and one space from each line."""
    return re.sub(r"(?m)^# ?", "", source)


def test_typed_cells_do_nothing_until_they_are_typed():
    assert len(TYPED) == 7
    for source in TYPED:
        assert source.startswith("## TYPE THIS LIVE")
        assert ast.parse(source).body == []
        assert ast.parse(uncomment(source)).body


def test_uncommented_cells_build_a_working_assistant(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "not-a-real-key")
    ns = {}
    for cell in CODE:
        source = uncomment(cell.source) if cell.source in TYPED else cell.source
        if source.startswith("%pip") or "getpass(" in source or "my_guesses" in source:  # the game asks a real model
            continue
        source = source.split("print(llm.invoke")[0].split("reply = llm_with_tools")[0]  # leave out calls to a real model
        exec(source, ns)
        if "def ask(" in source:
            break
    assert ns["chain"].first is ns["prompt"] and ns["chain"].last is ns["llm_with_tools"]
    ns["chain"] = ScriptedChain(wants("get_weather", city="Jaipur"), AIMessage("Sunny, 34 C."))
    history = []
    assert ns["ask"]("Weather in Jaipur?", history) == "Sunny, 34 C."
    assert [m.type for m in history] == ["human", "ai", "tool", "ai"]


def test_live_notebook_matches_the_finished_one():
    before = LIVE.read_bytes()
    try:
        subprocess.run([sys.executable, str(ROOT / "tools" / "build_live_notebook.py")], check=True, capture_output=True)
        assert LIVE.read_bytes() == before, "run tools/build_live_notebook.py again"
    finally:
        LIVE.write_bytes(before)
