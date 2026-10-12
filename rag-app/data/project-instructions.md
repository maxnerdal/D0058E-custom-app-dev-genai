# D0058E — Projektinstruktioner (agent med egen kunskapsbas)

Extraherat 2026-10-10 ur två Canvas-sidor (MHTML). Innehållet är identiskt med Canvas-exporten 2026-09-12; projektbeskrivningen senast ändrad i Canvas 2026-09-07.

- Projektbeskrivning: https://ltu.instructure.com/courses/28986/pages/project-description-an-agent-that-uses-your-own-knowledge-base
- Inlämning: due 2026-10-11 23:59, hård stopptid 2026-10-13 23:59, format pdf/md/docx/zip

## Project description: an agent that uses your own knowledge base

The project is where the course comes together. You take the multi-agent system from Module 3 and connect it to the retrieval system from Module 2, so that your agents can answer from documents you choose rather than only from what the model already knows.

The project is worth 2 of the 3 credits in this course, twice as much as both labs combined. It is Ladok module 0002, together with the oral presentation.

### The two parts

**Part 1: a working multi-agent system.** This is the Module 3 work. Define agents with roles, goals and backstories, write the task pipeline that connects them, and get a crew running end to end. Compare sequential and hierarchical execution and be able to say which suits your problem and why.

**Part 2: give your agents a knowledge base.** Extend the system so that at least one agent can retrieve from your own documents through the RAG pipeline you built in Module 2, instead of relying only on what the model was trained on.

**NOTE**

Part 2 is not built from nothing. The agents application already ships a `RAGQueryTool` in `agents-app/ai/tools.py`, and the Module 3 material includes a bonus task on wiring a RAG query tool into an agent. That is the starting point. Your job is to make it work end to end against documents you chose, and to show that it changes the answers.

### Choosing your topic

Choose a small, real body of documents where a general purpose model would struggle. The point is to show retrieval doing genuine work, so pick something the model cannot already know.

Good candidates:

- A set of course syllabi or study handbooks, where the agents answer questions about programmes and prerequisites
- Product manuals or internal documentation for a system you know
- A collection of research papers on one narrow topic
- Public documents published after the model's training cutoff

**WARNING**

Do not upload personal data, anything confidential, or anything you do not have the right to use. Everything runs on your own machine, but the same rules apply as anywhere else. If in doubt, use public documents.

**TIP**

Keep the scope small. A crew of two or three agents over a handful of documents, working properly, is worth far more than an ambitious design that never runs. Post your idea in the project forum before you start if you are unsure.

### What you must demonstrate

To pass, your project must show all of the following.

|  # |  Requirement |
|---|---|
|  1 |  A crew of at least two agents with distinct roles, goals and backstories, running end to end on a topic you chose |
|  2 |  A task pipeline where the output of one task feeds into the next |
|  3 |  At least one agent that retrieves from your own documents through the RAG pipeline |
|  4 |  Evidence that retrieval changes the answers, comparing the same question with and without the knowledge base |
|  5 |  A comparison of sequential and hierarchical execution, with a reasoned choice |
|  6 |  An honest account of what did not work, and what you would do differently |

Requirement 4 is the one students most often skip, and it is the one that shows the system is genuinely doing what you claim. Ask the same question twice, once with retrieval and once without, and show both answers.

Requirement 6 is not a formality either. Working with language models involves a great deal that does not behave as expected, and describing that clearly is part of the learning outcome about critical awareness.

### What to submit

One report, **maximum 10 pages**, plus the code you changed.

Your report should cover:

- **What you built and why**, including your topic and why retrieval helps for it
- **Your agent and task design**, with the roles you defined and how work flows
- **How the retrieval integration works**, and what the agent sees when it calls it
- **The comparison for requirement 4**, with the actual answers
- **The sequential against hierarchical comparison**
- **Screenshots and the exact commands and prompts you used**, as in the labs
- **What did not work**, and what you learned from it

Submit the code as text in the report, or as a zip of the files you changed. Do not submit the whole distribution, and never submit the model file.

### The oral presentation

You present and discuss your project on **Friday 16 October 2026**. This is where we check that the work is yours, so expect to be asked why you designed it the way you did and to explain any part of the code you submitted.

Sign-up opens once you have submitted the project. Keep the whole day free until you know your slot.

### How the project is assessed

The project is marked Complete or Incomplete. It is complete when all six requirements above are demonstrated in the report and you can discuss the work in the oral presentation.

**NOTE**

The Lab 3 rubric inside the agents application is a useful self-check for Part 1, even though the project is not marked out of points. If your Part 1 work would score well against that rubric, it is in good shape.

### Getting help

Use the project work forum. If you are unsure whether your idea is the right size, describe it there before you spend a week on it. The consultation sessions are also open for project questions.


## Project and oral presentation (inlämningssidan)

Submit your project report here. This assignment is Ladok module 0002, worth 2 of the 3 credits in this course.

Read [the project description](https://ltu.instructure.com/courses/28986/pages/project-description-an-agent-that-uses-your-own-knowledge-base) first. It sets out the two parts, the six requirements you must demonstrate, and what the report should cover.

### In short

Build a multi-agent system (Part 1, the Module 3 work), then connect it to the RAG pipeline from Module 2 so at least one agent can retrieve from documents you chose (Part 2).

Submit one report, **maximum 10 pages**, plus the code you changed. All work is individual.

**WARNING**

Submitting is not the last step. You also present and discuss the project orally on **Friday 16 October 2026**. Both are required for a pass. Sign-up opens once you have submitted, so keep the whole day free until you know your slot.

### Before you submit, check

- All six requirements from the project description are covered in the report
- Requirement 4 is included: the same question answered with and without the knowledge base, with both answers shown
- The report is within 10 pages
- Commands and prompts are pasted as text, not as screenshots of text
- You have not included the model file or the whole distribution
- You can explain every line of code you submitted

**NOTE**

You must be able to explain any code you submit. In the oral presentation we may ask about any part of it. See the page on unauthorized aids in the course information module.

