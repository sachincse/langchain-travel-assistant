# Teaching guide: a 35-minute interactive live demo

For the instructor. Use it to **rehearse**, then teach from a blank notepad and the notebook. The demo rules say not to teach from slides or prepared notes, so keep this page closed during the session.

**One sentence learners should leave with:** *"The model only reads and writes messages. Our code runs the tools and keeps the memory."*

**The rule that keeps it interactive:** never run a cell or finish a sketch before learners have guessed what comes next. Ask, wait five seconds, read a few answers aloud, then show the result.

## The plan

| Time | Part | You | Learners do this |
|---|---|---|---|
| 0:00 | Opening | Introduce yourself, show the finished chat | Solve a mystery: *how did it know which city?* |
| 2:00 | Warm-up | Ask four quick questions, set class rules | Answer in the chat |
| 4:00 | Sketch 1: the travel desk | Draw | Suggest what to give the clerk |
| 6:30 | Sketch 2: two trips | Draw, then run the role play | **Act out the program** |
| 10:30 | Sketch 3: the chain | Draw | Finish the sentence: "the bar means..." |
| 11:30 | Sketch 4: memory | Draw | Solve the opening mystery |
| 14:00 | Setup, data, model alone | Paste, then type | Vote yes or no: can it know our weather? |
| 17:00 | Tools | Type `get_weather`, paste the other two | Name any city to test |
| 20:00 | Bind and the guessing game | Type, then fill in the class's guesses | **Vote on which tool it will pick** |
| 23:00 | Chain | Type | Tell you what goes on each side of the bar |
| 25:00 | The loop | Type slowly, line by line | Spot what is missing |
| 29:00 | Without memory, then with it | Type | Predict both answers |
| 31:00 | Learners drive | Type *their* questions | **Try to confuse the assistant** |
| 33:00 | Close | Ask three questions | Answer in the chat |

This fits both sets of instructions: 30 to 35 minutes in the guidelines, and a 40-minute maximum in the assignment.

**Running late?** Skip in this order: the bonus cell, Step 11, Step 10, two of the four game questions. Never skip Steps 8 and 9 (without memory, then with memory). They are the heart of the demo.

**If the chat is quiet,** ask one named person an easy question, or offer two choices: "A or B?"

**If you are recording without an audience,** still ask each question, pause for three seconds, and say "you may have guessed..." before you continue.

## 0:00 Opening

Say it in your own words. This is the shape:

> "Hello everyone, I'm Sachin. I'm a Senior Machine Learning Engineer with about eight years in the field. **[One sentence about a real system you built that people used.]** Today we'll build a travel assistant that remembers what you told it. You will see every piece, and you will help me build it."

Show the four-question conversation from section 1 of the README. Point at the word "there":

> "Here is a mystery. The user never said Jaipur in this question. How did it know? Put your guess in the chat. We'll solve it in about ten minutes."

## 2:00 Warm-up and class rules

**Ask, and have people reply in the chat:**

1. "Type **1** if you work in software or data, **2** if you come from another field."
2. "Your Python level: **B** for beginner, **I** for intermediate, **A** for advanced."
3. "How many years have you been working?"
4. "In one line: your name and what you hope to build with GenAI." Read two or three aloud, by name.

| If most people are | Then |
|---|---|
| Beginners, or from other fields | Spend longer on the travel desk story and the role play. Paste more code and explain each line in words |
| Already using LangChain | Shorten the sketches. Spend the time on the loop and on harder questions in "learners drive" |

**Class rules, in 30 seconds:**

> "Put questions in the chat at any time. I'll stop for them after each sketch and after each coding step. If a question needs more time, I'll write it in a corner of my notepad and come back to it before we finish. Every few minutes I'll ask for a number: **1** too slow, **2** just right, **3** too fast."

## 4:00 Theory on the notepad

### Sketch 1: the travel desk (2.5 minutes)

```text
   YOU  --->  [ CLERK = model ]  --- asks for --->  ( weather )
                     |                              ( places  )   = TOOLS
                     |                              ( flights )
                [ NOTEPAD = history ]
```

Draw only the clerk first.

**Ask:** "This clerk speaks beautifully but knows nothing about our company. What would you give this clerk?" Draw the tools and the notepad as people suggest them, using their words.

### Sketch 2: two trips to the model, with a role play (4 minutes)

```text
   question -------------------->  MODEL
            <-- "run weather(Jaipur)"        trip 1: decide
   WE run it: 34 C, sunny
   question + request + result ->  MODEL
            <-- "Jaipur is sunny, 34 C"      trip 2: explain
```

**Role play, about two minutes.** Ask for two volunteers. You play our code, the `ask()` function.

| Role | Who | The only thing they may do |
|---|---|---|
| Model | Volunteer 1 | Say "please run weather for ...", **or** give the final answer. May not guess |
| Weather tool | Volunteer 2 | Read out one line of data: "Jaipur: 34 degrees, sunny, 10% rain" |
| Our code | You | Carry messages between them |

1. You ask the model: "What is the weather in Jaipur?"
2. The model says: "Please run weather for Jaipur."
3. You turn to the tool, get the data, and carry it back.
4. The model gives the final sentence.

**Then ask everyone:** "Who ran the weather function, the model or our code?" The answer is **our code**. This is easy to get wrong, so say it twice.

*No volunteers? Play all three parts yourself and point at each box in the sketch as you speak.*

### Sketch 3: the chain (1 minute)

```text
   history --> [ PROMPT ] --|--> [ MODEL ] --> reply
```

Say: "The bar means 'then pass it to'. That is all a chain is."

**Ask:** "So read this line to me in English." Look for: "take the history, arrange it in the prompt, then pass it to the model."

### Sketch 4: memory (2.5 minutes)

```text
   Without:   "What can I see there?"            -->  "Which city?"
   With:      "Weather in Jaipur?" + "Sunny" +
              "What can I see there?"            -->  "Amer Fort, Hawa Mahal"
```

Say: "The model forgets everything after each call. We send the notepad again every time."

**Ask:** "Now, who can solve the mystery from the start?" Praise the closest guess from the opening by name.

**Pace check:** 1, 2 or 3 in the chat.

## 14:00 Coding in Colab

Start with a new notebook. Keep the finished one open in another tab. **Paste** what is only setup. **Type** what teaches something.

| Time | Step | Ask before you run | What to point out |
|---|---|---|---|
| 14:00 | 1–2. Setup and data (paste) | – | "The key is in Colab secrets, never in a cell." |
| 15:30 | 3. Model alone (type) | "Can it know our weather? Yes or no?" | It has never seen our data |
| 17:00 | 4. Tools (type one, paste two) | "Give me any city." Test what they say | A city we don't cover returns a clear message, not a crash |
| 20:00 | 5. Bind (type) | "What will come back?" | The text is empty. It is the request slip from the role play |
| 21:00 | 5. The guessing game (paste) | Vote on each question, and type the class's guesses into the cell | "Umbrella" is not in our label, yet it picks weather |
| 23:00 | 6. Chain (type) | "What goes on the left of the bar? On the right?" | Same picture as sketch 3 |
| 25:00 | 7. The loop (type slowly) | See below | Same steps as the role play |
| 29:00 | 8–9. No memory, then memory (type) | "What will it say this time?" | One shared list is the only change |

**Type the loop in this order**, and let learners find each missing piece:

1. Call the chain once and print the reply. *Ask: "It asked for a tool. Who has to do something now?"*
2. Add the tool run and append the result. *Ask: "What would the model miss if I forgot this line?"* (It would never see the weather.)
3. Add the `if` with no tool calls. *Ask: "How do we know it has finished?"*
4. Wrap it in the `for`. *Ask: "Why not loop forever?"*

## 31:00 Learners drive

Say: "Now try to confuse it. Give me a follow-up question." Type what they send, using `chat("...")`. If the chat is slow, start with these:

| Question | What it shows |
|---|---|
| "Which of those two places is quicker to visit?" | It reads back from the history |
| "What about the weather in Paris?" | It admits it has no data |
| "Is there a direct flight from Delhi to Goa?" | It does not invent a flight |

A strange answer is useful. Ask the class: *"Was it the tool, the instructions or the model?"* Then print the history (Step 10) and look together.

## 33:00 Close

Ask, and let the chat answer:

1. "Who runs the tool?" *(Our code.)*
2. "Where is the memory?" *(In a list we send every time.)*
3. "What does the bar in a chain mean?" *(Then pass it to.)*

Give exercise 1 or 2 from the README as homework. Answer the questions in the corner of your notepad, and thank people by name.

## Questions you may get

| Question | A short answer |
|---|---|
| Is this an agent? | Yes, a simple one: a model in a loop with tools. |
| Why not use `create_agent` from the start? | It runs this same kind of loop for you. Writing it once by hand means you can fix it when it misbehaves. |
| Does the model learn from our chat? | Not here. Nothing inside the model changes. We send the messages again. |
| Is the memory still there tomorrow? | No, it is a Python list, so it goes when the notebook stops. A real app saves it in a database. |
| What if it picks the wrong tool? | Improve the description first, since that is what the model reads. Then test with many example questions. |
| Can it make things up? | Yes. In testing, one model named an airline that is not in our data. Tools and clear instructions reduce this but do not remove it, so check important facts in code. |
| Should the model do the maths, like 2 × 3,900? | Fine for a demo. In a real app, give it a calculator or pricing tool. |
| Could it book the flight? | You could add a booking tool. Ask the user to confirm before any action that spends money. |
| Can I use another model? | Yes. Change how `llm` is created, as long as the model supports tools. |

## Before the class

- [ ] **Protect your daily limit.** Groq's free plan allowed 100 requests a day per model when this was tested (December 2026), and one full notebook run uses about 25. **Rehearse** with `openai/gpt-oss-120b` and **teach** with `qwen/qwen3.8-27b`. Each has its own limit.
- [ ] **Typing Step 3 by hand?** Include `max_tokens=300`. Without it, Groq's free plan can stop the class with a `Request too large` error.
- [ ] Run the finished notebook once in Colab, the day before.
- [ ] Add `GROQ_API_KEY` to Colab secrets, and check that no key is visible on screen.
- [ ] Zoom the browser to about 125% and turn off notifications.
- [ ] Have a blank notepad or tablet ready. Practise the four sketches and the role play twice.
- [ ] Rehearse aloud with a timer, especially the loop. These timings are a plan, not a measured run.

**If a cell fails live,** read the error aloud and ask the class what it might mean. If it is not fixed in a minute, switch to the finished notebook.

**If Groq is down:** use Gemini. Add a free Gemini key to Colab secrets as `GEMINI_API_KEY`, create `llm` this way, then run Steps 5, 6 and 7 again.

```python
%pip install -q "langchain-google-genai==4.6.1"
from google.colab import userdata
from langchain_google_genai import ChatGoogleGenerativeAI

llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite", google_api_key=userdata.get("GEMINI_API_KEY"))
```

## Checklist against the assignment

| Requirement | Where it is covered |
|---|---|
| Built in Colab with LangChain | `travel_assistant.ipynb` |
| Includes a chain | Step 6: `prompt \| llm_with_tools` |
| Uses the three travel capabilities when relevant | Steps 4, 5 and 7 |
| Earlier messages matter later | Steps 8, 9 and 10 |
| Runs top to bottom, no keys inside | Step 1 reads the key from Colab secrets |
| Theory before code, in simple language | The four sketches and the role play |
| Opening, warm-up and class rules | 0:00 to 4:00 above |
| Learner engagement | The "Learners do this" column in the plan |
| **You still need to do** | Record the video with your face visible, set the video and Colab links to "anyone with the link can view", and send the list of modules you are comfortable teaching |
