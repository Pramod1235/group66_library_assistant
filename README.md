# Community Library Equipment Assistant (Group 66)

A small conversational application for lending shared library equipment. It keeps
individual copy records, blocks conflicting loans and reservations, records return
condition, and reports overdue loans. The included data is fictional.

## What works

- Inventory counts by equipment type and date range
- Reservations for a specific copy with overlap checks
- Loans for 1-30 days, with one open loan per copy
- Returns with condition updates; damaged items cannot be lent again
- Overdue-loan lookup
- Multi-turn requests that retain the copy, member, and dates until complete
- Clear failure replies for invalid IDs, conflicts, dates, and database errors

The conversational layer uses explicit intent patterns and slot filling. It does
not call an LLM or an external service. The rules and limitations are described
in [docs/design.md](docs/design.md).

## Requirements

- Python **3.10 or newer** and pip.
- A browser for the UI. FastAPI and Uvicorn are installed from `requirements.txt`.
- No Node.js, frontend build, API key, or external database is required.
- The CLI, core library tests, and notebook use Python's standard library.
  HTTP integration tests additionally need the web dependencies and `httpx`.

Run commands from the project root: the directory containing `README.md`,
`requirements.txt`, and the `app` folder.

## Run the browser application

### Windows / PowerShell

1. Open PowerShell and go to your checkout. This is the path used in this workspace;
   replace it if you cloned the project elsewhere.

   ```powershell
   cd C:\Drives\Documents\MyGit\group66_library_assistant
   python --version
   ```

   If `python` is not recognized, try `py --version` and use `py` for the
   virtual-environment creation command below.

2. Create a virtual environment and install dependencies. These commands use the
   environment's Python directly, so PowerShell script activation is unnecessary.

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

3. Start the UI and API server on **port 8081**:

   ```powershell
   .\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8081 --reload
   ```

4. Wait for the terminal to show `Application startup complete` and
   `Uvicorn running on http://127.0.0.1:8081`. Then open
   **[http://127.0.0.1:8081](http://127.0.0.1:8081)**.

Keep the server terminal open while using the app. Press **Ctrl+C** to stop it.
`--reload` restarts the development server when Python files change. Refresh the
browser after editing HTML, CSS, or JavaScript.

For later launches, you only need to change to the project directory and run
the command in step 3; you do not need to recreate the environment.

If the dependencies are already installed in your current Python environment,
you can also start the app with:

```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8081 --reload
```

### macOS / Linux

From the project root:

```bash
python3 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
./.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8081 --reload
```

Open **[http://127.0.0.1:8081](http://127.0.0.1:8081)** and keep the terminal running.

## Use the UI

1. Use **Borrow equipment**, **Make a reservation**, **Return an item**, or
   **Check overdue loans** to start a guided conversation, or type a request.
2. Answer the assistant's follow-up questions with the requested copy ID,
   member ID, condition, or dates.
3. Read the assistant's result to confirm whether the action succeeded.
   Inventory refreshes after each reply.

The equipment panel shows available and total copies. Search by equipment name,
select an item to ask about availability, or expand **Check availability by date**,
choose dates, and select **Apply dates**. **Clear dates** returns to today's
availability, and **Refresh** reloads the counts. The date filter checks
availability; it does not create a reservation.

Press **Enter** to send a message or **Shift+Enter** to add a line. Type `reset`
to clear an unfinished request in the current conversation. The **+** button
starts a new conversation after confirmation. Reloading the page also starts a
separate conversation. Neither action cancels existing loans or reservations.

### Demo records and example requests

Starting the server or CLI initializes `community_lib.db` in the project root
and seeds the following fictional records. Seeding is safe to repeat and does
not duplicate records or reset existing transactions.

| Equipment | Copy IDs |
| --- | --- |
| Projector | `P01-1`, `P01-2` |
| Camera | `C01-1`, `C01-2` |
| Cleaning robot | `R01-1`, `R01-2` |
| Drone | `D01-1`, `D01-2` |
| Speakers | `S01-1`, `S01-2` |

Member IDs: **`M001`** and **`M002`**. Padded copy IDs such as `C01-01` are also
accepted and normalized to `C01-1`.

```text
How many projectors are available?
What is C01-01?
Lend C01-1 to M001 for 7 days
Return C01-1 good
Reserve P01-1 for M001 from 2027-01-20 to 2027-01-22
Show overdue loans
Cancel reservation 1
```

Replace the example reservation dates with dates on or after today, and replace
`1` with the reservation ID returned by your own request. Loan, return,
reservation, and cancellation requests change the shared database.

Loans default to **7 days** if no duration is specified; explicitly request
**1–30 days** to choose another duration. Return conditions are `Good`, `Damaged`,
or `Under repair`. Damaged items and items under repair cannot be lent or reserved.

## API documentation

The UI and API run on the same server. The local base URL is
**`http://127.0.0.1:8081`**.

| URL | Purpose |
| --- | --- |
| [UI](http://127.0.0.1:8081/) | Browser application |
| [Swagger UI](http://127.0.0.1:8081/docs) | Interactive API documentation and request execution |
| [ReDoc](http://127.0.0.1:8081/redoc) | Readable API reference |
| [OpenAPI JSON](http://127.0.0.1:8081/openapi.json) | Machine-readable API schema |

These links work while the server is running. There is currently no API
authentication. The startup commands bind the server to your local machine.

### Try a request in Swagger UI

1. Open **[http://127.0.0.1:8081/docs](http://127.0.0.1:8081/docs)**.
2. Expand **POST /chat** and select **Try it out**.
3. Replace the request body with:

   ```json
   {
     "session_id": "demo-1",
     "message": "How many projectors are available?"
   }
   ```

4. Select **Execute** and read the response body and status code.
5. Reuse `demo-1` for follow-up messages in the same conversation. Use a different
   session ID to start a separate conversation.

Swagger requests use the same data as the UI and CLI; executing a loan or
reservation there creates a real record in the local demo database.

### POST /chat

Processes one conversational message. This endpoint handles inventory queries,
loans, returns, reservations, cancellations, and overdue lookups; there are no
separate transaction endpoints.

**Request header:** `Content-Type: application/json`

| JSON field | Type | Required | Validation |
| --- | --- | --- | --- |
| `session_id` | string | Yes | 1–100 characters; reuse for related messages |
| `message` | string | Yes | 1–1,000 characters |

Example response on a freshly seeded database:

```json
{
  "reply": "Projector: 2 available out of 2 total for 2026-12-10 to 2026-12-10."
}
```

Counts and dates depend on current records and the server's date. A response may
instead ask for a missing field or explain a business-rule failure. Read `reply`
to determine the outcome; **HTTP 200 alone does not mean a transaction succeeded**.

PowerShell example:

```powershell
$chatBody = @{
    session_id = "demo-1"
    message = "How many projectors are available?"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://127.0.0.1:8081/chat" -Method Post -ContentType "application/json" -Body $chatBody
```

macOS / Linux curl example:

```bash
curl -X POST 'http://127.0.0.1:8081/chat' \
  -H 'Content-Type: application/json' \
  -d '{"session_id":"demo-1","message":"How many projectors are available?"}'
```

For a multi-turn reservation, send these messages in order with the **same**
`session_id`, waiting for each reply:

```text
Reserve P01-1
M001
2027-01-20
2027-01-22
```

Use future dates suitable for your run. The assistant retains the requested
copy, member, and dates until it completes the request or you send `reset`.
Conversation state is stored in SQLite. Session IDs separate conversation state,
but all sessions share inventory, loans, and reservations.

### GET /inventory

Returns total and available physical-copy counts grouped by equipment name.

| Query parameter | Type | Default | Meaning |
| --- | --- | --- | --- |
| `start` | `YYYY-MM-DD` string | Today | First day of the availability range |
| `end` | `YYYY-MM-DD` string | `start` | Last day of the range, inclusive |

The end date must be on or after the start date. A copy is available only when
it is in good condition, has no open loan, and has no active reservation
overlapping the requested range. An open loan blocks availability even after
its due date, until the item is returned.

Example response on a freshly seeded database:

```json
{
  "Projector": {"total": 2, "available": 2},
  "Camera": {"total": 2, "available": 2},
  "Cleaning robot": {"total": 2, "available": 2},
  "Drone": {"total": 2, "available": 2},
  "Speakers": {"total": 2, "available": 2}
}
```

PowerShell examples:

```powershell
# Today's inventory
Invoke-RestMethod -Uri "http://127.0.0.1:8081/inventory"

# Availability for an inclusive date range
Invoke-RestMethod -Uri "http://127.0.0.1:8081/inventory?start=2027-01-20&end=2027-01-22"
```

macOS / Linux curl example:

```bash
curl 'http://127.0.0.1:8081/inventory?start=2027-01-20&end=2027-01-22'
```

### Response and error handling

| Status / response | Meaning | Client action |
| --- | --- | --- |
| `200` with `reply` from `/chat` | Assistant result, follow-up question, or business-rule error | Read the reply before assuming success |
| `200` with equipment counts from `/inventory` | Availability query succeeded | Display counts |
| `200` with `error` from `/inventory` | Invalid date or date range | Correct the query parameters |
| `422` with `detail` | Invalid request body, missing required field, or field length violation | Correct the request to match the schema |
| `500` | Unhandled server error | Check the server terminal for details |
| Connection refused / timeout | Server unreachable or request outcome unknown | Check the server and port; verify transaction status before retrying a write |

For example, `GET /inventory?start=2027-01-22&end=2027-01-20` returns
HTTP 200 with:

```json
{"error": "End date must be on or after start date."}
```

Database failures during chat return an explanatory `reply`. If an action cannot
be confirmed, it may already have committed; check the record before resubmitting.
The API does not provide an idempotency key for safely replaying write requests.

## Troubleshooting startup

| Symptom | What to do |
| --- | --- |
| Browser says **This site can't be reached** or **connection refused** | Start the server, wait for its startup message, and leave that terminal open. Open `http://127.0.0.1:8081`, matching the port in the terminal. |
| `python` is not recognized | Try `py` on Windows or install Python 3.10+ and reopen the terminal. |
| `No module named uvicorn` or `fastapi` | Install `requirements.txt` with the same Python executable used to launch the server. Use the `.venv` commands above to avoid environment mismatches. |
| `Could not import module "app.main"` or `No module named app` | Change to the project root before starting Uvicorn. |
| `[WinError 10048]` / address already in use | Stop the earlier app server with Ctrl+C in its terminal, then restart on 8081. If another application needs that port, choose another `--port` and change the browser URL to match. |
| UI shows availability or chat errors | Check the server terminal, confirm it is still running, and retry inventory with Refresh. Review transaction status before retrying a loan, reservation, or return. |
| UI looks unchanged after an edit | Refresh the page; if necessary use Ctrl+F5. |

To check the running server from a second PowerShell window:

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8081/inventory"
```

## Other ways to run

### Command-line interface

No third-party packages are needed:

```powershell
python -m app.cli
```

On macOS / Linux, use `python3`. Type requests at the prompt, `reset` to clear
an unfinished request, and `quit` to exit. The CLI shares `community_lib.db` with
the web application. Asking `What is C01-01?` describes the copy without selecting
it for an unfinished loan or reservation.

### Jupyter notebook

Open `Group_66_Community_Library_Assistant.ipynb` in an existing Jupyter installation
and run its cells from top to bottom. The notebook's application code uses only
Python's standard library. It creates **`community_lib_notebook.db`** in Jupyter's
current working directory, separate from the web/CLI database. Its examples use
a temporary database so they do not change notebook application data.

## Tests and reproducible demonstration

```powershell
python -m unittest discover -s tests -v
python -m app.demo
```

Use `python3` on macOS / Linux, or the virtual environment's Python executable
if you followed the UI setup. Core tests run without third-party packages.
Web integration tests are skipped when their optional dependencies are absent.
To include those checks in the Windows virtual environment:

```powershell
.\.venv\Scripts\python.exe -m pip install httpx
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

`app.demo` uses a fresh temporary database and a fixed clock of January 2026,
so its output is repeatable. The actual local run is saved in
`evidence/phase1_transcripts.txt`. The automated tests use isolated temporary
databases and do not alter the live demo database.

## Project files

The repository root contains the documentation, evidence, tests, and notebook.
`app/` is the single Python application package. Run commands from the repository
root so the CLI and web server share the same root-level `community_lib.db`.

| Path | Responsibility |
| --- | --- |
| `app/database.py` | Schema, connections, fictional seed data |
| `app/library.py` | Inventory, loan, return, reservation and overdue rules |
| `app/conversation.py` | Conversation coordination, slot filling and recovery |
| `app/nlp/parser.py` | Intent recognition and field extraction |
| `app/dialogue/` | Session persistence and copy/member clarification |
| `app/responses/messages.py` | Consistent assistant response wording |
| `app/cli.py` | Local interactive interface |
| `app/main.py` | FastAPI routes and browser UI hosting |
| `app/static/` | Browser interface: HTML, CSS, and JavaScript |
| `app/demo.py` | Reproducible scenario transcripts |
| `tests/` | Functional and negative tests |
| `docs/` | Design and report draft |
