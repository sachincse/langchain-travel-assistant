"""Make travel_assistant_live.ipynb, the type-along version, from the finished notebook.

Cells to type are commented out under a "TYPE THIS LIVE" line. All other cells run as they are.
Run this again whenever travel_assistant.ipynb changes.
"""
import json
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FINISHED = ROOT / "travel_assistant.ipynb"
LIVE = ROOT / "travel_assistant_live.ipynb"
finished = json.loads(FINISHED.read_text(encoding="utf-8"))
source = {c["id"]: "".join(c["source"]) for c in finished["cells"]}
cells = []


def add(kind, text, tag=None):
    cell = {"cell_type": kind, "id": f"live-{len(cells):02d}", "metadata": {"tags": [tag]} if tag else {}, "source": text.strip("\n").splitlines(keepends=True)}
    if kind == "code":
        cell = {**cell, "execution_count": None, "outputs": []}
    cells.append(dict(sorted(cell.items())))


def say(text): add("markdown", textwrap.dedent(text))
def run(text, why="RUN THIS CELL"): add("code", f"# {why}\n{text}", "run")


def type_live(what, text):
    """Comment out the code. Ctrl + / in Colab removes one # from every line, which leaves working code."""
    lines = [f"# {l}" if l.strip() else "" for l in text.strip("\n").splitlines()]
    add("code", "\n".join([f"## TYPE THIS LIVE: {what}", "## Delete these lines and type, or select all (Ctrl + A) and press Ctrl + / to uncomment.", *lines]), "type")


def between(cell, start, end=None):
    """Part of a finished cell: from the text `start` up to the text `end`."""
    text = source[cell]
    a = text.index(start)
    a = text.rfind("\n", 0, a) + 1  # keep the indentation, so that dedent works
    return textwrap.dedent(text[a:text.index(end, a) if end else None]).strip("\n")


say("""
    # Build a conversational travel assistant with LangChain

    **Live version.** We write the cells marked **TYPE THIS LIVE** together. Run all the other cells as they are, from the top.

    The finished notebook is [travel_assistant.ipynb](https://colab.research.google.com/github/sachincse/langchain-travel-assistant/blob/main/travel_assistant.ipynb).
""")
say(source["cell-01"])
add("code", source["cell-02"], "run")
run(source["cell-03"])
say(source["cell-04"])
run(source["cell-05"])

say("""
    ## Step 3. Meet the model

    **Guess first:** can the model tell us the weather in **our** data? Yes or no?
""")
type_live("create the model and ask it one question", between("cell-07", "from langchain_groq", "# max_tokens") + "\n\n" + between("cell-07", "llm = ChatGroq", "else:") + "\n\n" + between("cell-07", "print(llm.invoke"))
run("USE_GEMINI = False\n\nif USE_GEMINI:\n" + textwrap.indent(between("cell-07", "from langchain_google_genai", "print(llm.invoke"), "    ")
    + '\n    print(llm.invoke("Say hello in one short sentence.").text)', "BACKUP: Groq is down, or you only have a Gemini key? Change False to True and run this cell.")

say("""
    ## Step 4. Turn Python functions into tools

    A **tool** is an ordinary Python function plus a label that the model can read.
""")
run(between("cell-10", "from langchain_core.tools", "@tool\ndef get_weather"))
type_live("our first tool", between("cell-10", "@tool\ndef get_weather", "\n\n\n@tool\ndef get_attractions"))
run(between("cell-10", "@tool\ndef get_attractions"), "RUN THIS CELL: two more tools, made the same way")
say("**Try it:** give me any city. No model is involved yet, this is only our function.")
run('print(get_weather.invoke({"city": "jaipur"}))\nprint(get_weather.invoke({"city": "Paris"}))')
say("This is the label the model will read:")
run(source["cell-14"])

say("""
    ## Step 5. Tell the model about the tools

    **Guess first:** we ask about the weather in Jaipur. What will come back: a sentence, a number, or something else?
""")
type_live("give the tools to the model", source["cell-16"])
say("""
    ### Game: which tool will it pick?

    Vote first: `get_weather`, `get_attractions`, `search_flights` or `no tool`. Replace each `"?"` with the class's guess.
""")
run(source["cell-18"])

say("""
    ## Step 6. Build the chain

    First the prompt: our instructions, then an empty slot for the conversation so far.
""")
run(between("cell-21", "from langchain_core.prompts", "chain = prompt"))
say("**Guess first:** the `|` sign means \"then pass it to\". What goes on its left, and what goes on its right?")
type_live("the chain", between("cell-21", "chain = prompt"))

say("""
    ## Step 7. Run the tools and carry the history

    The model can only ask. **Who has to run the tool, and what must happen to the result?**
""")
run(between("cell-23", "from langchain_core.messages", "def ask("))
type_live("the loop", between("cell-23", "def ask("))

say("""
    ## Step 8. A conversation with no memory

    Each question gets a new empty list `[]`. **Guess first:** what will it say to the second question?
""")
type_live("two questions, no memory", source["cell-25"])
say("""
    ## Step 9. The same assistant, with memory

    Now both questions share **one** list. **Guess first:** will the second answer be different?
""")
type_live("two questions, one shared list", source["cell-27"])
say("**Guess first:** will it need a tool for the second question here?")
run(source["cell-28"])
say("**Your turn:** give me a follow-up question that only makes sense because of the messages above.")
run(source["cell-30"])

say(source["cell-31"])
run(source["cell-32"])
say(source["cell-33"])
run(source["cell-34"])
say(source["cell-35"])
run(source["cell-36"])
say(source["cell-37"])
run(source["cell-38"])

LIVE.write_text(json.dumps({**finished, "cells": cells}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
print(LIVE.name, "-", len(cells), "cells,", sum("type" in c["metadata"].get("tags", []) for c in cells), "to type")
