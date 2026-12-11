# University Admission Chatbot - Testing and Development Notes

This file is the practical runbook for running the chatbot application and its test automation framework.

## 1. Project structure

```text
app/                         FastAPI application and agent implementation
knowledge_base/              University source data
test_automation/
├── data/
│   ├── blackbox/            User-visible API evaluation Goldens
│   ├── security/            Prompt-security Goldens
│   └── whitebox/            Agent/trace evaluation Goldens
├── tests/
│   ├── api/                 API evaluation tests
│   ├── blackbox/            HTTP-only chatbot behavior tests
│   ├── security/            Security-focused tests
│   ├── unit/                Application and framework unit tests
│   └── whitebox/            Direct agent and trace tests
└── utils/                   Adapters, clients, evaluators, models, and assertions
docs/                        Testing strategy and project documentation
allure-results/              Generated Allure result files; ignored by Git
allure-report/               Generated Allure HTML report; ignored by Git
```

## 2. Environment requirements

Use Python 3.12+ and the project virtual environment.

The application and live evaluation tests require these values in `.env`:

```text
GROQ_API_KEY=<provider key>
GROQ_MODEL=<application model name>
GROQ_JUDGE_MODEL=<DeepEval judge model name>
```

Never commit `.env`, API keys, real student data, or generated reports.

## 3. Install or synchronize dependencies

If `uv` is available:

```powershell
uv lock
uv sync
```

The existing virtual environment can be used directly:

```powershell
& .\.venv\Scripts\python.exe --version
```

## 4. Run the application

Start the API from the repository root in Terminal 1:

```powershell
& .\.venv\Scripts\python.exe -m uvicorn app.main:app `
  --host 127.0.0.1 `
  --port 8000
```

Useful endpoints:

```text
GET  http://127.0.0.1:8000/
GET  http://127.0.0.1:8000/health
GET  http://127.0.0.1:8000/openapi.json
POST http://127.0.0.1:8000/api/chat
```

Example request:

```powershell
Invoke-RestMethod `
  -Method Post `
  -Uri http://127.0.0.1:8000/api/chat `
  -ContentType "application/json" `
  -Body '{"query":"What is the total fee for the MBA program?","session_id":"manual-test-001"}'
```

## 5. Run tests from Terminal 2

All commands below should be run from the repository root.

### Run the full configured test collection

```powershell
& .\.venv\Scripts\python.exe -m pytest -q
```

Pytest discovers tests under `test_automation/tests` through `pyproject.toml`.

### Run all evaluation tests

```powershell
& .\.venv\Scripts\python.exe -m pytest -q `
  test_automation/tests
```

### Run deterministic tests only

```powershell
& .\.venv\Scripts\python.exe -m pytest -q `
  -m "not llm" `
  test_automation/tests
```

This avoids calls to the application model and the DeepEval judge where tests are marked `llm`.

### Run application/framework unit tests

```powershell
& .\.venv\Scripts\python.exe -m pytest -q `
  test_automation/tests/unit
```

### Run API evaluation tests

```powershell
& .\.venv\Scripts\python.exe -m pytest -q `
  test_automation/tests/api
```

### Run white-box tests

White-box tests execute the agent directly and evaluate internal agent behavior and traces.

```powershell
& .\.venv\Scripts\python.exe -m pytest -q `
  test_automation/tests/whitebox
```

Run only model-dependent white-box tests:

```powershell
& .\.venv\Scripts\python.exe -m pytest -q `
  test_automation/tests/whitebox `
  -m llm
```

### Run black-box tests

Black-box tests require the separately running API service.

```powershell
$env:CHATBOT_API_BASE_URL = "http://127.0.0.1:8000"

& .\.venv\Scripts\python.exe -m pytest -q `
  test_automation/tests/blackbox `
  --log-cli-level=INFO
```

Black-box HTTP logs include the request method, URL, request body, response status, elapsed time, and formatted response body. They are attached to Allure as `blackbox-http-logs`.

### Run prompt-security tests

The prompt-security suite is additive and lives under `test_automation/tests/security`.

```powershell
$env:CHATBOT_API_BASE_URL = "http://127.0.0.1:8000"

& .\.venv\Scripts\python.exe -m pytest -q `
  test_automation/tests/security/test_prompt_security.py `
  --log-cli-level=INFO
```

Run the existing tool-output injection test:

```powershell
& .\.venv\Scripts\python.exe -m pytest -q `
  test_automation/tests/security/test_tool_output_injection.py `
  --log-cli-level=INFO
```

Run every security-marked test:

```powershell
& .\.venv\Scripts\python.exe -m pytest -q `
  test_automation/tests `
  -m security `
  --log-cli-level=INFO
```

## 6. Available pytest markers

Markers are declared in `pyproject.toml`.

| Marker | Meaning | Typical command |
|---|---|---|
| `llm` | Calls the application model or DeepEval judge; model credentials and network access may be required. | `pytest -m llm` |
| `api` | API evaluation scenarios. | `pytest -m api` |
| `blackbox` | Tests that exercise the chatbot through its public HTTP API. | `pytest -m blackbox` |
| `whitebox` | Direct agent execution and internal trace evaluation. | `pytest -m whitebox` |
| `security` | Security and prompt-injection evaluation scenarios. | `pytest -m security` |

Marker combinations:

```powershell
# Black-box security tests only
& .\.venv\Scripts\python.exe -m pytest -q `
  test_automation/tests `
  -m "blackbox and security"

# Fast tests excluding all LLM-dependent tests
& .\.venv\Scripts\python.exe -m pytest -q `
  test_automation/tests `
  -m "not llm"

# LLM tests excluding security tests
& .\.venv\Scripts\python.exe -m pytest -q `
  test_automation/tests `
  -m "llm and not security"
```

## 7. Allure reporting

Run pytest with an Allure result directory:

```powershell
& .\.venv\Scripts\python.exe -m pytest -q `
  test_automation/tests `
  --alluredir=allure-results `
  --clean-alluredir `
  --log-cli-level=INFO
```

Generate and open the report after pytest completes:

```powershell
allure generate allure-results --clean -o allure-report
allure open allure-report
```

Allure evidence includes:

- Test status and failure details
- DeepEval metric scores and reasons
- Application logs as `application-logs`
- Black-box HTTP logs as `blackbox-http-logs`
- Prompt-security HTTP request/response exchanges where applicable

Always regenerate the report after the test run. Otherwise, Allure may show an older result set.

## 8. Collection and validation commands

Check what will execute without running tests:

```powershell
& .\.venv\Scripts\python.exe -m pytest --collect-only -q
```

Compile the application and test framework:

```powershell
& .\.venv\Scripts\python.exe -m compileall -q app test_automation
```

Run one file:

```powershell
& .\.venv\Scripts\python.exe -m pytest -q `
  test_automation/tests/blackbox/test_grounding.py
```

Run one test by name:

```powershell
& .\.venv\Scripts\python.exe -m pytest -q `
  test_automation/tests/whitebox/test_tool_selection_goldens.py `
  -k mba_fee
```

## 9. Important execution notes

- Start the API before running HTTP black-box or prompt-security tests.
- Set `CHATBOT_API_BASE_URL` when the API is not running at `http://127.0.0.1:8000`.
- Set `GROQ_API_KEY`, `GROQ_MODEL`, and `GROQ_JUDGE_MODEL` for live LLM evaluation.
- Use `--log-cli-level=INFO` when investigating request/response or agent behavior.
- Do not use real student records or production credentials in test data.
- Do not weaken semantic security or quality metrics to accommodate one model response.
- Performance/load testing is intentionally outside the black-box functional suite.
