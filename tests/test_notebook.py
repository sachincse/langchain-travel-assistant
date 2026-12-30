"""Offline checks for the notebook. No API key and no network needed.

Run with:  pytest -q
"""
import os
from pathlib import Path

import nbformat
import pytest
from langchain_core.messages import AIMessage

NOTEBOOK = Path(__file__).parent.parent / "travel_assistant.ipynb"


class ScriptedChain:
    """Stands in for `prompt | model`: gives prepared replies and records what it was sent."""

    def __init__(self, *replies):
        self.replies = list(replies)
        self.seen = []

    def invoke(self, inputs):
        self.seen.append(list(inputs["history"]))
        return self.replies.pop(0)


def wants(tool_name, **args):
    return AIMessage("", tool_calls=[{"name": tool_name, "args": args, "id": "call-1"}])


@pytest.fixture
def nb(monkeypatch):
    """Run the notebook's own cells (all but the ones that call a real model)."""
    monkeypatch.setenv("GROQ_API_KEY", "not-a-real-key")
    cells = {}
    for cell in nbformat.read(NOTEBOOK, as_version=4).cells:
        for tag in cell.metadata.get("tags", []):
            cells.setdefault(tag, cell.source)
    ns = {}
    exec(cells["data"], ns)
    ns["os"] = os  # imported by the setup cell, which also installs packages
    exec(cells["model"].split("print(")[0], ns)
    exec(cells["tools"], ns)
    exec(cells["bind"].split("reply =")[0], ns)
    exec(cells["chain"], ns)
    exec(cells["ask"], ns)
    return ns


def test_weather(nb):
    assert nb["get_weather"].invoke({"city": " jaipur "})["temp_c"] == 34
    assert nb["get_weather"].invoke({"city": "Bangalore"})["city"] == "Bengaluru"
    assert "error" in nb["get_weather"].invoke({"city": "Paris"})


def test_attractions(nb):
    places = nb["get_attractions"].invoke({"city": "Goa"})["attractions"]
    assert [p["name"] for p in places] == ["Basilica of Bom Jesus", "Baga Beach"]
    assert "error" in nb["get_attractions"].invoke({"city": "Paris"})


@pytest.mark.parametrize("query, expected", [
    ({"origin": "Delhi", "destination": "Jaipur"}, ["AI-101", "6E-221"]),
    ({"origin": "delhi"}, ["AI-101", "6E-221", "AI-305"]),
    ({"destination": "Goa"}, ["UK-822", "6E-517"]),
])
def test_flight_search(nb, query, expected):
    assert [f["flight"] for f in nb["search_flights"].invoke(query)["flights"]] == expected


def test_no_direct_flight_is_reported(nb):
    assert "error" in nb["search_flights"].invoke({"origin": "Delhi", "destination": "Goa"})


def test_a_city_name_the_tool_cannot_read_gets_a_second_try(nb):
    """The model once sent the names in Chinese. The tool's reply must show it which names work."""
    nb["chain"] = ScriptedChain(wants("search_flights", origin="德里", destination="斋浦尔"),
                                wants("search_flights", origin="Delhi", destination="Jaipur"), AIMessage("Two flights."))
    assert nb["ask"]("Can I fly there from Delhi?", history := []) == "Two flights."
    assert "Delhi" in history[2].content and "Jaipur" in history[2].content
    assert "AI-101" in history[4].content
    assert "city names in English" in nb["prompt"].invoke({"history": []}).messages[0].content


def test_prompt_puts_instructions_first_then_history(nb):
    messages = nb["prompt"].invoke({"history": [("human", "hello")]}).to_messages()
    assert [m.type for m in messages] == ["system", "human"]


def test_final_solution_is_a_chain_of_prompt_then_model(nb):
    assert nb["chain"].first is nb["prompt"]
    assert nb["chain"].last is nb["llm_with_tools"]


def test_tool_result_goes_back_to_the_model(nb):
    nb["chain"] = ScriptedChain(wants("get_weather", city="Jaipur"), AIMessage("Sunny, 34 C."))
    history = []
    assert nb["ask"]("Weather in Jaipur?", history) == "Sunny, 34 C."
    assert [m.type for m in nb["chain"].seen[1]] == ["human", "ai", "tool"]
    assert "34" in nb["chain"].seen[1][-1].content
    assert [m.type for m in history] == ["human", "ai", "tool", "ai"]


def test_second_question_sees_the_first(nb):
    nb["chain"] = ScriptedChain(AIMessage("Jaipur is sunny."), AIMessage("Amer Fort."))
    history = []
    nb["ask"]("Weather in Jaipur?", history)
    nb["ask"]("What can I see there?", history)
    assert [m.content for m in nb["chain"].seen[1]] == [
        "Weather in Jaipur?", "Jaipur is sunny.", "What can I see there?"]


def test_loop_stops_and_keeps_history_clean(nb):
    nb["chain"] = ScriptedChain(*[wants("get_weather", city="Goa") for _ in range(3)])
    history = []
    assert nb["ask"]("?", history, max_rounds=3).startswith("Sorry")
    assert history == []


def cell_with(text):
    return next(c.source for c in nbformat.read(NOTEBOOK, as_version=4).cells if c.cell_type == "code" and text in c.source)


@pytest.mark.parametrize("key, model", [("gsk_example", "ChatGroq"), ("AQ.example", "ChatGoogleGenerativeAI")])
def test_one_key_of_either_kind_is_enough(monkeypatch, key, model):
    for name in ("GROQ_API_KEY", "GEMINI_API_KEY"):
        monkeypatch.setenv(name, "")
    monkeypatch.setattr("getpass.getpass", lambda prompt: key)
    ns = {}
    exec(cell_with("getpass(") + "\n" + cell_with("service =").split("print(")[0], ns)
    assert type(ns["llm"]).__name__ == model


def test_reply_length_is_capped_for_the_free_plan(nb):
    """Without a cap, Groq can refuse a request as "too large" (about 1,000 output tokens a minute)."""
    assert nb["llm"].max_tokens and nb["llm"].max_tokens <= 500
