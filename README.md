# Build a Conversational Travel Assistant with LangChain

A beginner-friendly lesson on four ideas that sit behind most AI assistants: **messages, tools, chains and conversation history**.

You will build a small assistant that checks the weather, suggests places to see and searches flights. All the data is fake and lives inside the notebook, so there is no travel API to set up.

| File | What it is |
|---|---|
| [travel_assistant.ipynb](travel_assistant.ipynb) | The notebook. Runs from top to bottom. **[Open it in Google Colab](https://colab.research.google.com/github/sachincse/langchain-travel-assistant/blob/main/travel_assistant.ipynb)** |
| [travel_assistant_live.ipynb](travel_assistant_live.ipynb) | The type-along version. Seven key cells are commented out for you to type; the rest just run. **[Open it in Google Colab](https://colab.research.google.com/github/sachincse/langchain-travel-assistant/blob/main/travel_assistant_live.ipynb)** |
| [Travel_Assistant_Lesson.pdf](Travel_Assistant_Lesson.pdf) | This page as a PDF |
| [Theory slides](presenter/Travel_Assistant_Theory_Slides.pptx) | For teachers. 16 PowerPoint slides with click-to-reveal answers. Download the file and start the slide show |
| [Presenter notes](presenter/Presenter_Notes.html) | For teachers. A second-screen page with a timer, what to say and ask, and fixes for common problems. Download the file and open it in a browser, because GitHub shows only its code |

**You should already know:** basic Python (functions, lists, dictionaries). If you have seen a simple LangChain prompt before, even better.

**How to use this page:** stop at each **Quick check** and answer it in your head before you read on.

---

## 1. What we are building

This is a real conversation with the finished assistant. You may see slightly different wording, because the model writes each reply fresh. Lines marked `[tool]` show when it looked something up.

```text
YOU: What is the weather in Jaipur?
   [tool] get_weather {'city': 'Jaipur'}
BOT: Jaipur is sunny at 34°C with a 10% chance of rain.

YOU: What can I see there?
   [tool] get_attractions {'city': 'Jaipur'}
BOT: In Jaipur you can visit Amer Fort, a heritage site needing about 3 hours,
     and Hawa Mahal, a landmark taking about 1 hour.

YOU: Can I fly there from Delhi?
   [tool] search_flights {'destination': 'Jaipur', 'origin': 'Delhi'}
BOT: Yes, there are two direct flights from Delhi to Jaipur: AI-101 at 08:10 for ₹4200
     and 6E-221 at 18:45 for ₹3900.

YOU: How much would the cheaper one cost for two people?
BOT: The cheaper flight is 6E-221 at ₹3900 each, so two people would pay ₹7800.
```

Two things to notice:

- The user said **"there"** and **"the cheaper one"**. The assistant understood both, because it could see the earlier messages.
- The last question used **no tool**. The prices were already in the conversation.

---

## 2. The big picture

Imagine a new clerk at a travel desk. The clerk speaks well but knows nothing about your company's data. So you give the clerk three phone numbers to call, a notepad, and a fixed way of working.

| At the travel desk | In our program | Its job |
|---|---|---|
| The clerk | **Model** | Understands the question and writes the reply |
| Three phone numbers | **Tools** | Look up weather, attractions and flights |
| The notepad | **History** | Keeps everything said so far |
| The fixed way of working | **Chain** | Read the instructions and notepad first, then respond |
| The desk manager | **`ask()` function** | Makes the calls the clerk requests, and updates the notepad |

```mermaid
flowchart LR
    U(["You"]) -->|"1. question"| A["ask()<br/>our Python function"]
    A -->|"2. everything said so far"| P
    subgraph CH["Chain"]
        P["Prompt<br/>instructions + history"] --> M["Model<br/>knows the tool labels"]
    end
    M -->|"3. tool request<br/>or final answer"| A
    A -->|"4. run it"| T["Tools<br/>weather, attractions, flights"]
    T -->|"5. result"| A
    T --- D[("Fake travel data")]
    A --- H[("History<br/>a Python list")]
```

Everything passes through `ask()`. The model never touches the data itself.

**Quick check.** A friend says, "The AI opened the weather database and read it." What is wrong with that?

<details>
<summary>Answer</summary>

The model never opened anything. It asked for the weather, our function read the data, and `ask()` carried the result back.

</details>

---

## 3. The four ideas

### Idea 1: A conversation is a list of messages

A chat with a model is a list, and each item has a **role** that says who is speaking.

| Role | Who is speaking | Example |
|---|---|---|
| `system` | Us, giving instructions | "You are a friendly travel assistant." |
| `human` | The user | "What is the weather in Jaipur?" |
| `ai` | The model | "Jaipur is sunny." *or* "please run `get_weather`" |
| `tool` | Our function, reporting back | `{"temp_c": 34, "rain_chance": 10}` |

### Idea 2: A tool is a function with a label

The model cannot see our data. We write a normal Python function that can, and `@tool` adds a label the model can read.

```python
@tool
def get_weather(city: str) -> dict:
    """Get the current weather for one city: condition, temperature in Celsius and chance of rain in percent."""
    city = clean_city(city)
    if city not in FAKE_WEATHER_DB:
        return {"error": f"No weather data for {city}", "cities_we_cover": list(FAKE_WEATHER_DB)}
    return {"city": city, **FAKE_WEATHER_DB[city]}
```

The label has three parts: the **name**, the **description** (the text in triple quotes) and the **inputs**. The model picks a tool by reading these, so a vague description leads to wrong choices.

> **The most common misunderstanding:** the model does *not* run the tool. It only writes a request, such as "please run `get_weather` with city = Jaipur". Our code runs it.

When we ask about Jaipur, this is what the model sends back:

```text
Text:       ''
Tool calls: [{'name': 'get_weather', 'args': {'city': 'Jaipur'}, ...}]
```

The text is empty. All we get is the request.

**Quick check.** Which tool should the model pick for *"Will I need an umbrella in Mumbai?"* The word "umbrella" is not in any label.

<details>
<summary>Answer</summary>

`get_weather`. The model matches the *meaning* of the question with the label, and that label mentions the chance of rain. The notebook has a small game where you guess first and then compare.

</details>

### Idea 3: A chain passes the output of one step to the next

```python
chain = prompt | llm_with_tools
```

Read the `|` sign as "then pass it to". Our chain has two steps:

```mermaid
flowchart LR
    I["History<br/>+ new question"] --> P["Prompt<br/>puts our instructions first,<br/>then the conversation"]
    P -->|"ordered messages"| M["Model<br/>reads it all"]
    M --> O["Reply<br/>an answer, or a tool request"]
```

Without the chain we would repeat "arrange the messages, then call the model" every time. The chain gives those two steps one name.

### Idea 4: History is what makes "there" mean something

The model remembers nothing between calls. Each call starts fresh. The assistant only *seems* to remember, because we send the earlier messages again every time.

```mermaid
flowchart TB
    subgraph NO["Without history"]
        direction LR
        A1["What can I see there?"] --> A2["Model"] --> A3["Which city are you<br/>referring to?"]
    end
    subgraph YES["With history"]
        direction LR
        B1["What is the weather in Jaipur?<br/>Jaipur is sunny at 34°C...<br/>What can I see there?"] --> B2["Model"] --> B3["In Jaipur you can visit<br/>Amer Fort and Hawa Mahal"]
    end
    NO ~~~ YES
```

It is the same model and the same question. Only the list we sent is different.

**Quick check.** You restart the notebook and ask "What can I see there?" Will it still know you mean Jaipur?

<details>
<summary>Answer</summary>

No. The history was a Python list, and restarting the notebook cleared it. A real app saves the list in a database.

</details>

---

## 4. Follow one question through the program

When a tool is needed, the program calls the model **twice**: once to decide what to look up, and once to turn the result into a sentence.

```mermaid
sequenceDiagram
    participant U as You
    participant A as ask()
    participant C as Chain (prompt + model)
    participant T as get_weather
    U->>A: What is the weather in Jaipur?
    A->>C: Call 1: the question
    C-->>A: Please run get_weather, city = Jaipur
    A->>T: city = Jaipur
    T-->>A: Sunny, 34 °C, 10% rain
    A->>C: Call 2: question + request + result
    C-->>A: Jaipur is sunny at 34°C...
    A-->>U: Shows the answer, saves all 4 messages
```

---

## 5. The loop that ties it together

This is the most important piece of code in the lesson.

```python
def ask(question, history, max_rounds=5):
    new_messages = [HumanMessage(question)]

    for _ in range(max_rounds):
        reply = chain.invoke({"history": history + new_messages})
        new_messages.append(reply)

        if not reply.tool_calls:              # the model wrote a real answer
            history.extend(new_messages)      # remember this whole turn
            return reply.text

        for call in reply.tool_calls:         # the model asked for one or more tools
            print(f"   [tool] {call['name']} {call['args']}")
            result = tools_by_name[call["name"]].invoke(call)
            new_messages.append(result)       # the model reads this in the next round

    return "Sorry, I could not work that out. Could you ask in a different way?"
```

```mermaid
flowchart TD
    S(["New question"]) --> C["Call the chain with<br/>history + new messages"]
    C --> Q{"Did the model<br/>ask for a tool?"}
    Q -->|"Yes"| R["Run the tool and<br/>add the result to the messages"]
    R --> C
    Q -->|"No, it wrote an answer"| H["Save the turn in history"]
    H --> E(["Show the answer"])
```

**Why each part exists**

| Code | Why we need it |
|---|---|
| `history + new_messages` | The model must see the earlier turns *and* the current one |
| `if not reply.tool_calls` | No request means the model is finished |
| `for call in reply.tool_calls` | The model may ask for several tools at once, such as weather in two cities |
| `history.extend(...)` at the end | If something fails halfway, the history stays clean |
| `max_rounds=5` | Stops a confused model from looping forever |

**Quick check.** What would the model be missing if we forgot `new_messages.append(result)`?

<details>
<summary>Answer</summary>

It would never see the weather. The function would run, but nobody would tell the model what it found.

</details>

---

## 6. Watch the history grow

Here is the list after the four questions from section 1. Step 10 in the notebook prints it (long lines are cut here).

```text
 1. human | What is the weather in Jaipur?
 2. ai    | please run get_weather({'city': 'Jaipur'})
 3. tool  | {"city": "Jaipur", "condition": "Sunny", "temp_c": 34, "rain_chance": 10}
 4. ai    | Jaipur is sunny at 34°C with a 10% chance of rain.
 5. human | What can I see there?
 6. ai    | please run get_attractions({'city': 'Jaipur'})
 7. tool  | {"city": "Jaipur", "attractions": [{"name": "Amer Fort", ...
 8. ai    | In Jaipur you can visit Amer Fort, a heritage site needing about 3 hours, ...
 9. human | Can I fly there from Delhi?
10. ai    | please run search_flights({'destination': 'Jaipur', 'origin': 'Delhi'})
11. tool  | {"flights": [{"flight": "AI-101", "from": "Delhi", "to": "Jaipur", ...
12. ai    | Yes, there are two direct flights from Delhi to Jaipur: AI-101 at 08:10 ...
13. human | How much would the cheaper one cost for two people?
14. ai    | The cheaper flight is 6E-221 at ₹3900 each, so two people would pay ₹7800.
```

The prompt step adds our instructions on top of this list every time. Leaving those out, this is how much we send:

| Question | Messages sent to the model | Model calls |
|---|---|---|
| 1. Weather in Jaipur? | 1, then 3 | 2 |
| 2. What can I see there? | 5, then 7 | 2 |
| 3. Fly there from Delhi? | 9, then 11 | 2 |
| 4. The cheaper one for two? | 13 | 1 |

The list grows with every turn, and we send all of it each time. Long conversations therefore get slower and cost more. Real products often shorten or summarise old messages.

---

## 7. When the data has no answer

Our tools return a clear message instead of crashing, and the instructions tell the model not to guess.

```text
YOU: What about the weather in Paris?
   [tool] get_weather {'city': 'Paris'}
BOT: I don't have weather data for Paris. We only cover Delhi, Jaipur, Mumbai, Bengaluru and Goa.

YOU: Is there a direct flight from Delhi to Goa?
   [tool] search_flights {'destination': 'Goa', 'origin': 'Delhi'}
BOT: No, there are no direct flights from Delhi to Goa.
```

"Do not guess" is an instruction, not a guarantee. While testing this lesson, one model described flight UK-822 as "Air India Express". Our data has no airline names, so it made that up. We added "do not add details the tool did not return, such as airline names" to the instructions.

It can also get a number wrong. In one of our test runs on Gemini, the assistant said flight AI-101 costs ₹4,900. The tool had returned ₹4,200. When we repeated the question, it was right every time, which makes this kind of mistake easy to miss.

The inputs it sends to a tool can go wrong too. In a few of our test runs, the Qwen model on Groq asked `search_flights` for "德里" and "斋浦尔", which are Delhi and Jaipur in Chinese. The tool found nothing, so the assistant wrongly said there were no flights. We made two changes. The instructions now ask for city names in English, and when `search_flights` finds nothing it also returns the cities it knows, so the model can correct itself and try again.

Good instructions lower the risk but do not remove it. Real products also test many questions and check important details, such as prices, in code.

---

## 8. Run it yourself

**First, get one free key.** Either service works, and neither needs a payment card. Use your own key, because the free limits are shared by everyone who uses the same one.

| | Google Gemini | Groq |
|---|---|---|
| Where | [aistudio.google.com/apikey](https://aistudio.google.com/apikey) | [console.groq.com/keys](https://console.groq.com/keys) |
| Sign in with | Your personal Google account. A college or office account may be blocked | An email, Google or GitHub account |
| Then | If you are new, Google creates a project and a key for you. If you see no key, click **Create API key** | Click **Create API Key** and copy it |
| Check | **Billing Tier** says **Free tier**. Do not click "Set up billing" | Nothing else to set |
| Good to know | You must be 18 or older. Google may ask you to scan a QR code with your phone | 100 requests a day per model when tested in December 2026, enough for about four full runs |
| Secret name in Colab | `GEMINI_API_KEY` | `GROQ_API_KEY` |

**Then run the notebook:**

1. [Open the notebook in Google Colab](https://colab.research.google.com/github/sachincse/langchain-travel-assistant/blob/main/travel_assistant.ipynb) and choose **File > Save a copy in Drive**, so that your changes are kept.
2. Click the **key icon** on the left, add a secret with the name from the table, paste your key as its value, and turn on notebook access.
3. Run the cells one at a time, from the top.

Never paste a key into a cell, a chat or a screenshot. If a key gets out, delete it and make a new one.

**If something goes wrong**

| What you see | What to do |
|---|---|
| A box asking for your key | The Colab secret is missing or notebook access is off. Paste the key, or fix the secret and run the cell again |
| A cell pauses, sometimes for 20 seconds or more | The free plan limits how much you can send per minute. The notebook waits and tries again |
| `Request too large ... output tokens per minute` | Groq reserves room for the longest reply the model might give, and the free plan allows about 1,000 output tokens a minute. In Step 3, keep `max_tokens=300` when creating `llm`, then run Step 3 and the later cells again |
| An error that mentions `requests per day` | You have used the day's free requests for this model (100 when this was tested in December 2026). In Step 3, switch to `openai/gpt-oss-120b`, which has its own limit, then run the later cells again |
| `Your prepayment credits are depleted` | This Gemini key belongs to a project on the paid plan. Create a key in a project marked **Free tier** |
| A new Gemini key does not work | Wait one minute and try again. New keys can take a moment to start |
| `NameError: name 'chain' is not defined` | An earlier cell was skipped. Use **Runtime > Run before** |
| The assistant mixes up old questions | Run `history = []` to start a new conversation |

---

## 9. Practice

Try each one before you read the answer.

**1. (Easy)** Add Udaipur to the weather data and ask about it. Did the tool or the chain have to change?

<details>
<summary>Answer</summary>

```python
FAKE_WEATHER_DB["Udaipur"] = {"condition": "Clear", "temp_c": 31, "rain_chance": 5}
```

Nothing else changes. The tool reads whatever is in the data, and the chain does not know the data exists.

</details>

**2. (Medium)** Let users ask for flights under a certain price, such as *"Show me flights under 4000 rupees."*

<details>
<summary>Answer</summary>

Add an input, mention it in the description, and add one more condition:

```python
@tool
def search_flights(origin: str | None = None, destination: str | None = None,
                   max_price_inr: int | None = None) -> dict:
    """Search direct flights. Origin, destination and maximum price in INR are all optional."""
    matches = [
        flight for flight in FAKE_FLIGHTS_DB
        if (not origin or flight["from"] == clean_city(origin))
        and (not destination or flight["to"] == clean_city(destination))
        and (max_price_inr is None or flight["price_inr"] <= max_price_inr)
    ]
    if not matches:
        return {"error": "No direct flights found", "cities_we_cover": list(FAKE_WEATHER_DB)}
    return {"flights": matches}
```

Then run the cells for Steps 5, 6 and 7 again, so the model gets the new label.

</details>

**3. (Medium)** Two users chat at the same time. How do you keep their conversations apart?

<details>
<summary>Answer</summary>

Give each user their own list:

```python
from collections import defaultdict

conversations = defaultdict(list)
ask("What is the weather in Goa?", conversations["asha"])
ask("What is the weather in Delhi?", conversations["ravi"])
```

If they shared one list, Ravi could be told about Asha's trip.

</details>

**4. (Think)** After 200 messages the history is too long. What would you remove first, and what might break?

<details>
<summary>Answer</summary>

Remove the oldest messages, one **whole turn** at a time. A tool request and its result must stay together, because a result with no request makes no sense to the model.

What might break: words like "there" or "the first flight" may point to something you removed. A common fix is to keep a short summary of the older part.

</details>

---

## 10. Words to remember

| Word | Plain meaning |
|---|---|
| **Model (LLM)** | A program trained on a lot of text that can read and write language |
| **Prompt** | Everything we send to the model: instructions plus conversation |
| **Tool** | A function the model can ask us to run |
| **Tool call** | The model's written request to run a tool |
| **Bind** | Attach the tool labels to the model |
| **Chain** | Steps joined so each output feeds the next step |
| **History** | The list of earlier messages we send again each time |
| **Agent** | A model working in a loop with tools until it has an answer. That is what we built |

LangChain also has a ready-made version of this loop, `create_agent`. The last cell of the notebook shows it.

---

## For developers

The notebook's tools, chain and loop have offline tests that need no API key:

```bash
pip install -r requirements-dev.txt
pytest -q
```

To rebuild the PDF after editing this page: `python tools/build_pdf.py` (uses Google Chrome and an internet connection).
