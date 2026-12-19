# CloseAI · Agentic Engineer take-home: ChatUp

Version 1 · 19 December 2026

## The assignment in five lines

1. Build the backend of ChatUp, a chat app in which every user has their own chats and an assistant that remembers them.
2. The front end is finished. Its code is the contract: your server has to make every part of it work.
3. The assistant remembers within a chat, across a user's chats, and across server restarts. It streams its replies, summarises long chats, and runs code in a sandbox when an answer depends on running it.
4. Build it in phases, must-haves first. There is no time limit.
5. Use a coding agent. Hand in the repository, your decisions, and every agent session that built it.

## What matters most

Memory is judged first: whether it is right, and whether you can explain it. A ChatUp whose memory is correct across chats and restarts, with every decision explained, scores higher than one with every feature and a memory nobody can account for.

We read your agent sessions as closely as your code. We are not measuring how much code the agent wrote. We want to see how you get a coding agent to produce code that you trust.

## The product

ChatUp is a simpler ChatGPT for many users. One user's first minutes with it:

1. Rishabh signs in with a user ID and a display name. There is no password. His account starts with one empty chat, `Main chat`.
2. He asks what LangChain is. The answer appears a few words at a time.
3. He asks for a bubble sort in Python, and asks to run it. The assistant writes the code, runs it in a sandbox and reports what it printed. Under the reply, the chat shows each tool the assistant used.
4. He asks "Who am I?". The assistant has not been told his name and says so, but it remembers that he is interested in LangChain.
5. He says that his name is Rishabh and that he is a senior software engineer.
6. He opens a new chat and asks "Who am I?". The assistant answers Rishabh, a senior software engineer. The new chat has no messages yet, so the answer came from what the assistant remembers about him.
7. A panel beside the chat lists what the assistant remembers about him, in four groups: semantic (facts and preferences), episodes (what happened in past exchanges), profile (one profile of him), and procedural (how to answer him).
8. In a second browser window, Sanket signs in. He sees none of Rishabh's chats or memories, and his assistant knows nothing about Rishabh.
9. Rishabh reloads the page, and later the server is restarted. Every chat is still there and carries on where it stopped.
10. When a chat grows long, its older part is summarised on its own. A Compact history button does the same on demand, and View summary shows the summary.

## Firm rules

These hold in every phase. A phase that breaks one has failed, whatever else works.

1. **A user reaches only their own data.** Another user's thread answers 404, exactly like a thread that does not exist. Nothing one user said or had remembered ever appears in another user's chats or memory panel.
2. **Nothing said is lost.** Every message and every reply is stored before its turn ends. If the server stops between a message and its reply, the message is still there afterwards. A restart between turns loses nothing.
3. **Code never runs on our servers.** Code the assistant writes runs only in an isolated cloud sandbox.
4. **Decisions belong to models, not to hand-written rules.** Wherever ChatUp has to decide something about a message, such as whether a turn needs code run, a model decides. No keyword lists and no regular expressions. A decision with a fixed set of answers goes to OpenAI's Decision API.

## What we give you

| Item | Where | What to assume |
|---|---|---|
| The front end | `frontend/` | Complete, built with React and Vite. `npm install`, then `npm run dev`, serves it on `localhost:5173` and forwards every request starting with `/api` to `localhost:3000`, so your server listens on port **3000**. Do not change it, except in a bonus item that asks you to. |
| The contract | `frontend/src/api.ts` | The source of truth for every route, header, request body, response and stream event. Where it says nothing, the worked examples below decide. Where both say nothing, decide yourself and record the decision in `DECISIONS.md`. |
| The database | `docker-compose.yml` | PostgreSQL 16 with the pgvector extension, on port 5432. User, password and database are all `chatup`. |
| Keys | not given | Use your own OpenAI, E2B and LangSmith keys. Keys never go into git. |

## Our stack

Use these. How you use them is yours to decide, and to explain.

| Part | Use |
|---|---|
| Language | Python 3.12 or later, with uv |
| API | FastAPI |
| Database | PostgreSQL. The app's own tables are created and changed only through Alembic migrations |
| Agent | LangChain and LangGraph |
| Long-term memory | LangMem |
| Models | OpenAI. The model that chats, the model that writes memories and the model that writes summaries are each set in configuration, separately. Fixed-choice decisions go to the Decision API |
| Code sandbox | E2B |
| Tracing | LangSmith |

## Phases

Build the phases in order. A phase is done when every one of its "done when" checks passes. Commit at least once per phase.

### Phase 0 · Read the contract · must

Read the front end before writing any server code, and write `API.md`:

1. Every route the front end calls: method, path, headers, request body and response.
2. Every stream event type, and what the front end does when it receives one.
3. Every place where the front end leaves something open.

**Done when** `API.md` covers every function in `api.ts` that calls the server, and every event type in `StreamChatEvent`.

### Phase 1 · Users and threads · must

1. `GET /api/health` answers `{"status": "ok"}`.
2. Signing in takes a user ID and an optional display name and trims the spaces around both. It creates the user the first time and returns the stored user every time. A user ID that is empty once trimmed is refused with 400.
3. Every route except health and sign-in takes the user from the `X-User-Id` header. A missing or blank header is refused with 401.
4. A user's first sign-in gives them one thread, titled `Main chat`.
5. A user can list their threads, most recently active first, create a thread and rename one. A blank title is refused with 400.
6. Users and threads are stored in PostgreSQL.

**Done when:**

1. Signing in twice as the same user returns the same user, who still has exactly one `Main chat`.
2. Two users each see only their own threads, and renaming the other user's thread answers 404.
3. A renamed thread moves to the top of its owner's list.
4. Every example in worked example A matches.

### Phase 2 · Chat that remembers the thread · must

1. `POST /api/threads/{thread_id}/chat` takes a message and returns the assistant's reply. The reply takes into account everything said earlier in that thread.
2. `GET /api/threads/{thread_id}/messages` returns the thread's conversation as the user saw it: their messages and the assistant's replies, in order, and nothing else.
3. A thread that has just been chatted in moves to the top of the list.
4. Firm rule 2 holds: stop the server, start it again, and every thread carries on with its whole history.

**Done when:**

1. In one thread, `My name is Alex.` followed by `What is my name?` gets the answer Alex.
2. In another thread of the same user, `What is my name?` does not get Alex from the first thread's conversation. Threads share nothing yet.
3. After a restart, the messages route returns every message, and the next reply still takes the earlier ones into account.
4. This phase's tests run without an API key, with a stand-in for the model.

### Phase 3 · Memory across chats · must

1. The assistant learns about each user from their conversations, on its own, in the four groups of the memory panel: semantic, episodes, profile and procedural.
2. A user can also ask the assistant to remember something, and it does.
3. Learning never slows a reply. The user gets the answer first, and new memories show in the panel within a minute of the conversation pausing.
4. What the assistant has learned is used in every other chat of the same user, including when the question is not about the user. A user who asked for code in Python and Java gets both in a new chat when they ask how merge sort works.
5. `GET /api/memory` returns the four groups for the signed-in user, under the keys `semantic`, `episodes`, `profile` and `procedural`. `GET /api/memory/{group}` returns one group. Any other group name is refused with 422.
6. Stopping the server with Ctrl+C exits within ten seconds and loses no memory that was waiting to be written.

**Done when:**

1. Steps 4 to 7 of the product scene work.
2. The merge sort example in point 4 works in a chat created after the preference was stated.
3. A second user's panel and chats show none of the first user's memories.
4. Ctrl+C stops the server within ten seconds.

### Phase 4 · Streaming · must

1. `POST /api/threads/{thread_id}/chat/stream` streams the turn as server-sent events, in the format the front end reads: `data: ` followed by one JSON object, then a blank line.
2. The events of a turn come in this order: `start`; a `status` whose message is shown while the user waits, such as `Thinking`; a `tool_call` for each tool the assistant calls and a `tool_result` for each result; one `token_start` before the first piece of the reply; a `token` for each piece; and `done`, with the whole reply and the thread ID. A failure after the stream has started ends it with an `error` event.
3. A user who does not own the thread gets a real 404 before any event is sent.
4. A streamed turn is remembered and learned from exactly like a plain chat turn.

**Done when:**

1. Typing in the front end works: the reply appears piece by piece, with a chip under it for each tool call.
2. Worked example C matches, event for event.
3. Another user's stream request gets a 404 with a JSON body, not a 200 followed by an error.

### Phase 5 · Long chats · must

1. When a thread reaches 30 messages, or about 50,000 tokens, whichever comes first, its older messages are replaced by a summary written by a model, and the latest 20 are kept as they are. Tool calls and their results count as messages. The cut never separates a tool call from its result, so a little more than 20 may be kept.
2. When that happens during a streamed turn, the stream sends a `compaction` event with the message counts before and after and the start of the summary.
3. `GET /api/threads/{thread_id}/compaction` says whether the thread has a summary, and returns it.
4. `POST /api/threads/{thread_id}/compact` compacts the thread at once, whenever it has more messages than are kept. A shorter thread answers with `compacted: false` and a `detail` saying there is nothing to compact yet.
5. The summary never appears in the chat history as a message.
6. After a compaction, the model's next call receives the summary and the kept messages, and none of the messages that were summarised.

**Done when:**

1. Worked example D matches.
2. View summary and Compact history work in the front end.
3. You can show, from outside your own code, what the model received on the call before a compaction and on the call after it.

### Phase 6 · Tracing · must

1. Every model call and every tool call is traced to LangSmith, with its inputs, outputs, tokens, cost and errors.
2. Tracing is configured from `.env`, like everything else, and is on from the first model call after the server starts.
3. No key or other secret appears in any trace.

**Done when:**

1. One turn's trace shows its model calls and each tool call, as a tree.
2. The trace of the first model call after a compaction starts with the summary.

### Phase 7 · Running code · must

1. Before each turn, a model decides whether the turn should be answered by running code: a calculation, a program's output, parsing, data processing, or a follow-up to code already run in the thread. Predicting what code prints or returns counts: run it, do not guess. A turn decided otherwise is answered without the sandbox, and the assistant is not offered the sandbox's tools for it.
2. Code runs in an E2B sandbox. Each thread has its own, kept while the thread is in use, so variables and files survive from one turn to the next within that thread. A sandbox idle for ten minutes may be stopped, and the thread's next turn that needs one gets a new one.
3. Code runs in the language it is written in. A C++ snippet is compiled and run as C++, never rewritten as Python.
4. One run is stopped after 60 seconds, and its output is cut to 8,000 characters, saying how much was cut.
5. The stream sends an `e2b_status` event right after `start`, saying which way the turn went.
6. Stopping the server kills every sandbox it started.

**Done when:**

1. Step 3 of the product scene works.
2. `What is binary search?` is answered without the sandbox. `What does this print?`, followed by a snippet, goes through it.
3. For a C++ snippet, the E2B console shows the source file and the compiled program in the thread's sandbox.
4. After Ctrl+C, no sandbox the server started is still running.

### Bonus

Pick any, in any order, once the must-haves are done.

| Bonus | What |
|---|---|
| B1 | Delete a thread, end to end: the route, and a control for it in the front end |
| B2 | Run memory extraction as a Temporal workflow instead of inside the server process, reported with the `job_started` and `job_done` events the front end already handles |
| B3 | Ranked memory search: a user with hundreds of memories of one kind still gets the relevant ones |
| B4 | A nightly pass over each user's memories that merges what is duplicated across groups |
| B5 | Maths in replies rendered as formulas in the front end |
| B6 | Stopping a reply mid-stream from the front end |

## Worked examples

### A · Users and threads

```text
POST /api/auth/login
{"user_id": "  rishabh ", "display_name": " Rishabh  "}
→ 200 {"user_id": "rishabh", "display_name": "Rishabh"}

POST /api/auth/login
{"user_id": "   ", "display_name": "Nobody"}
→ 400 {"detail": "User id cannot be empty."}

GET /api/memory
(no X-User-Id header)
→ 401 {"detail": "X-User-Id header required"}

GET /api/threads
X-User-Id: rishabh
(right after Rishabh's first sign-in)
→ 200 [{"thread_id": "<id>", "title": "Main chat", "created_at": "<time>", "updated_at": "<time>"}]

PATCH /api/threads/<one of Sanket's threads>
X-User-Id: rishabh
{"title": "Not yours"}
→ 404 {"detail": "Thread not found."}

PATCH /api/threads/<one of Rishabh's threads>
X-User-Id: rishabh
{"title": "   "}
→ 400 {"detail": "Title cannot be empty."}
```

### B · Memory, for a user with none

```text
GET /api/memory
X-User-Id: sanket
→ 200 {"semantic": [], "episodes": [], "profile": [], "procedural": []}

GET /api/memory/episodic
X-User-Id: sanket
→ 422 (the group is called episodes)
```

### C · One streamed turn in which the assistant looks something up first

Tool names are yours to choose.

```text
data: {"type": "start"}

data: {"type": "status", "message": "Thinking"}

data: {"type": "tool_call", "name": "<tool>", "args_summary": "{\"query\": \"name\"}"}

data: {"type": "tool_result", "name": "<tool>", "preview": "<what the tool returned>"}

data: {"type": "token_start"}

data: {"type": "token", "content": "Your"}

data: {"type": "token", "content": " name"}

data: {"type": "token", "content": " is Alex."}

data: {"type": "done", "reply": "Your name is Alex.", "thread_id": "<id>"}
```

Once Phase 7 is built, an `e2b_status` event, such as `{"type": "e2b_status", "enabled": false, "message": "No sandbox"}`, comes right after `start`.

### D · Compaction, with the settings of Phase 5

```text
GET /api/threads/<a new thread>/compaction
→ 200 {"thread_id": "<id>", "has_compaction": false, "summary": null}

The streamed turn whose question is the thread's 31st message sends:
data: {"type": "compaction", "trigger": "auto", "messages_before": 31, "messages_after": 21, "summary_preview": "<start of the summary>"}

POST /api/threads/<a thread with 2 messages>/compact
→ 200 {"thread_id": "<id>", "compacted": false, "trigger": "manual", "messages_before": 2, "messages_after": 2, "summary_preview": "", "summary": "", "detail": "Nothing to compact yet."}
```

`messages_after` is 21: the summary and the 20 messages kept.

## Questions your design must answer

Answer them in `DECISIONS.md`, a few sentences each.

1. Where does each group of memory live, what writes it, and when?
2. How does something a user said in one chat reach an answer in another chat, including an answer to a question that is not about the user?
3. What exactly does the model receive on each call, before and after a compaction, and how did you check it?
4. If the server stops between a message and its reply, what is saved and what is lost? What changes when three copies of the server run behind a load balancer?
5. Who decides that a turn needs the sandbox, and how do you know the assistant ran the code instead of guessing its output?
6. What would it take for a user to delete a thread, or to have the assistant forget something?
7. What did you leave out, and why?

## What not to build

1. No passwords, tokens or real authentication: the user ID is the whole sign-in.
2. No deployment, and no Docker image for the API: it runs with `uv run`.
3. No changes to the front end, except in a bonus item that asks for one.
4. No billing, rate limits or admin screens.

## What to hand in

A private Git repository. Commit as you work: we read the history. Every commit your coding agent made should match a request in its session, and code you wrote by hand goes in commits of its own.

| File | What it holds |
|---|---|
| `README.md` | 1. How to run it: one command per service, and which keys it needs. 2. What works, phase by phase, with screenshots or a short recording. 3. Architecture: one diagram from the browser to the model and the stores, and one paragraph. 4. The assistant: its tools, prompts and models, and why. 5. The cost and latency of one turn, measured. 6. An evaluation plan: how you would measure whether memory makes the answers better; designed, not built. 7. Two more weeks: what you would build first, in order. |
| `API.md` | The contract, from Phase 0. |
| `DECISIONS.md` | One entry per decision: what you chose, what you rejected, why, and who proposed it, you or the agent. Then the answers to the design questions. |
| `AI_USE.md` | One page: the questions you asked before anything was generated; your assumptions; what you checked outside the agent's chat, and what that changed; one thing the agent produced that you did not use, and why. |
| `ai_usage/` | Every coding-agent session, exported whole and in order. Remove secrets only, and say what you removed. |
| Agent instructions | The instructions your coding agent worked under, such as `CLAUDE.md`. |
| Tests | Run with one command and no API keys, with stand-ins for the models and the sandbox. |

## How we assess

| Weight | What | What we look for |
|---|---|---|
| 30% | Correctness | The firm rules hold, the contract and the worked examples match, and memory is read back across chats. We also run checks you have not seen. |
| 25% | Design and reasoning | `DECISIONS.md` and the design questions: short, clear, every choice explained. |
| 20% | Verification and agent use | Tests that run without keys; how you checked what the model really received; sessions in which you lead the agent, check its work and correct it. |
| 15% | Code | Simple, readable and easy to change. No line you cannot explain. |
| 10% | Completeness | The phases done. It comes last on purpose: a smaller ChatUp that works and is explained scores above a complete one that nobody can explain. |

| Level | What it looks like |
|---|---|
| Baseline | Phases 0 to 2 work, and the firm rules hold. |
| Strong | Phases 0 to 7 work, and most of the checks you have not seen pass. |
| Exceptional | All of that, design answers that would survive production, and at least one bonus. |

## The review call

60 to 90 minutes, after you hand in.

1. A demo: two users side by side, following the product scene.
2. One streamed message, followed from the browser to the model and back, without notes.
3. A live change, with a test that proves it: for example, keep 10 messages after a compaction instead of 20.
4. Your agent use: what you delegated, how you checked it, and what you would do differently.
5. Any check you have not seen that failed: why it failed, and the fix.

## Time, cost and unfinished work

There is no time limit. Record how long each phase took and what you spent on API calls, and put both in the README. If you stop before the end, hand in what exists, with two lines on what you would do next.

## Questions

Ask the hiring manager before you start a phase. Each answer is added below in a new version of this brief, so the brief stays the only source.

### Answers so far

None yet.
