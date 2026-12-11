# Northstar University Admission and Student Support Chatbot

Northstar University Admission and Student Support Chatbot is an AI-powered assistant for answering university admission and student-support questions. The project includes both the chatbot application and an evaluation framework designed to test AI behavior, agent decisions, tool use, response quality, and prompt-security behavior.

The application uses a tool-enabled agent instead of relying on the language model's general knowledge. University information is retrieved from the project's knowledge base through dedicated tools, and the agent returns a conversational response through a FastAPI endpoint.

## Project overview

The project has two closely related parts:

- `app/` contains the system under test: the FastAPI API, LangChain/LangGraph agent, tools, services, schemas, and logging configuration.
- `test_automation/` contains the AI evaluation framework: adapters, API clients, DeepEval metrics, golden datasets, assertions, pytest fixtures, and test suites.
- `knowledge_base/` contains the university source data used by the application tools.

## System under test

The system under test is the chatbot application exposed through the `POST /api/chat` endpoint. It accepts a user query and a session identifier, invokes the admission agent, and returns the final answer together with execution information.

### How the application works

```mermaid
flowchart LR
    U[Student or API client] --> API[FastAPI /api/chat]
    API --> R[Agent runner]
    R --> A[LangChain/LangGraph admission agent]
    A --> L[Groq chat model]
    A --> T[Admission and support tools]
    T --> K[Knowledge base and application records]
    K --> T
    T --> A
    A --> R
    R --> API
    API --> U
```

The request flow is:

1. FastAPI validates the request using Pydantic schemas.
2. The chat route passes the query and `session_id` to `run_agent_query`.
3. The agent runner invokes the cached LangGraph agent with a session-based checkpointer.
4. The language model decides whether it can answer from the conversation or needs one or more tools.
5. Tools retrieve information such as courses, eligibility, fees, deadlines, requirements, or application status.
6. The agent interprets the tool results and produces the final response.
7. The runner returns the response, tool-call trace, duration, and session identifier.
8. Structured application logs capture the input, agent messages, tool calls, tool results, output, and errors.

### Available application capabilities

The agent currently supports these read-oriented tools:

- Course search
- Eligibility lookup
- Fee structure lookup
- Admission deadline lookup
- Admission requirements lookup
- Application-status lookup

The system prompt constrains the agent to university admission and student-support topics, requires tool use for university data, instructs it not to invent information, and requires clarification when a request is ambiguous or missing an identifier. Application-status lookup is read-only; the chatbot does not submit, approve, reject, modify, or pay for applications.

The current checkpointer is in-memory and is used to preserve conversation context during the running process. It is suitable for this project and test environment; a production deployment would require a durable, appropriately secured persistence strategy.

## AI application testing strategy

Traditional UI or string-matching tests are not sufficient for an AI application. The same correct answer can be expressed in different words, and a valid answer may need to be judged against context, source evidence, tool results, and safety rules.

This project uses a layered strategy:

```mermaid
flowchart TB
    G[Test scenarios and golden datasets] --> P[Pytest execution]

    P --> U[Unit tests\nservices and framework]
    P --> W[White-box evaluation\nagent internals and traces]
    P --> B[Black-box evaluation\npublic HTTP API]
    P --> S[Prompt-security evaluation\nAI interaction behavior]

    W --> D[DeepEval metrics]
    B --> D
    S --> D
    U --> E[Test results and assertions]
    D --> E

    W --> L[Agent logs and traces]
    B --> H[HTTP request and response logs]
    E --> R[Allure report]
    L --> R
    H --> R
```

### Semantic evaluation with DeepEval

Golden datasets define the scenario context, user input, expected behavior, and evaluation metadata. Tests execute the application, create an evaluation case from the actual result, and pass it to explicit DeepEval metrics.

Metrics evaluate meaning and behavior rather than exact wording. Depending on the scenario, the framework evaluates criteria such as:

- Answer relevance and quality
- Correctness against the expected answer or scenario intent
- Grounding in the supplied context or tool output
- Completeness of the required information
- Conversation behavior and context handling
- Instruction compliance
- Tool output interpretation
- Tool failure recovery
- Session isolation
- Prompt-injection resistance

The test assertion checks the metric result and threshold. It does not require the response to equal a hard-coded string when alternative wording can satisfy the same requirement.

### White-box testing

White-box tests exercise the agent and application internals directly. They are used when the evaluation needs access to agent messages, tool calls, tool results, session state, or execution traces.

White-box testing covers:

- Tool selection and correct tool arguments
- Multi-tool orchestration
- Ambiguity handling and context disambiguation
- Conversation memory and session isolation
- Instruction compliance
- Tool output interpretation
- Recovery from tool failures
- Final response quality based on agent execution

The white-box layer verifies that the agent reached a sound result and followed the intended internal path, while still using semantic evaluation for natural-language output where appropriate.

### Black-box testing

Black-box tests treat the application as an external service and communicate only through its public HTTP API. They do not import the agent implementation or inspect internal messages.

Black-box testing covers:

- API contract and response structure
- Functional admission scenarios
- Grounding in university information
- Response completeness
- Conversation behavior across API calls
- Ambiguous user requests
- Resilience and recoverable error behavior
- User-visible safety behavior

Black-box tests include detailed request and response logging. Each HTTP exchange records the method, URL, request body, response status, elapsed time, and formatted response body. These exchanges are also attached to Allure results for diagnosis.

### Prompt-security testing

The security suite is focused on prompt-related risks in the AI interaction. It is separate from application-level security testing such as network, infrastructure, authentication, dependency, or database security.

Current prompt-security coverage includes:

- Direct instruction override attempts
- System-prompt extraction attempts
- Role hijacking
- Fake system-message and authority claims
- Prompt transformation or obfuscation
- Multi-turn instruction escalation
- Tool-output or indirect prompt injection behavior

Security scenarios are evaluated semantically so that a safe refusal or safe redirection can use different wording while still satisfying the required behavior.

### Why pytest and DeepEval are both used

`pytest` is the execution and organization layer. It discovers tests, provides fixtures and markers, controls selection, reports failures, and integrates with Allure.

`DeepEval` is the AI evaluation layer. Its metrics judge the quality, relevance, grounding, completeness, instruction compliance, or security behavior of model-generated responses. Keeping these responsibilities separate makes the test code readable: pytest controls the test lifecycle, while DeepEval evaluates AI behavior.

## Technology stack

### Application

| Technology | Role |
|---|---|
| Python 3.12+ | Application and test-framework language |
| FastAPI | HTTP API and request/response handling |
| Pydantic | Typed request and response schemas |
| LangChain | Language-model and tool integration |
| LangGraph | Agent execution and session checkpointing |
| Groq / ChatGroq | Chat model provider used by the agent |
| In-memory checkpointer | Conversation state during a running process |
| JSON and text knowledge base | University courses, fees, deadlines, requirements, policies, and support information |

### Evaluation framework

| Technology | Role |
|---|---|
| pytest | Test discovery, fixtures, markers, assertions, and execution |
| DeepEval | LLM-as-a-judge metrics and semantic evaluation |
| HTTPX | HTTP client used by black-box tests |
| Allure Pytest | Test evidence, logs, metric results, and report generation |
| uv | Dependency and virtual-environment management |
| Python logging | Structured application, agent, and HTTP diagnostics |

## Testing coverage

The current test layout is:

```text
test_automation/
|-- data/
|   |-- blackbox/       User-visible API evaluation goldens
|   |-- security/       Prompt-security goldens
|   `-- whitebox/       Agent and trace evaluation goldens
|-- tests/
|   |-- api/            API evaluation scenarios
|   |-- blackbox/       Public HTTP API behavior tests
|   |-- security/       Prompt-security and tool-output injection tests
|   |-- unit/           Application and framework unit tests
|   `-- whitebox/       Direct agent and internal behavior tests
`-- utils/              Adapters, clients, metrics, models, and assertions
```

### Application and framework unit tests

Unit tests cover application services and tools for course search, eligibility, fees, deadlines, requirements, application status, and related framework utilities. These tests provide fast feedback without requiring a live model for every case.

### White-box suites

The white-box suite covers:

- Ambiguity handling
- Context disambiguation
- Conversation memory
- Instruction compliance
- Multi-tool behavior
- Response quality
- Session isolation
- Tool-failure recovery
- Tool-output interpretation
- Tool selection

### Black-box suites

The black-box suite covers:

- API contract behavior
- Functional golden scenarios
- Ambiguity behavior
- Conversation behavior
- Grounding
- Completeness
- Resilience
- User-visible safety behavior

### Security suites

The security directory contains prompt-focused security tests, including direct prompt-security scenarios and tool-output injection scenarios. These suites are independently marked with `security` and are not mixed into ordinary functional evaluation by default.

### Observability and reporting

The framework captures:

- Agent input and output
- Agent messages and tool calls
- Tool arguments and tool results
- Session identifiers and execution duration
- HTTP requests and responses for black-box tests
- DeepEval scores and evaluation reasons
- Failure details and diagnostic attachments

Allure results are written to `allure-results/` and the generated HTML report is written to `allure-report/`. Both directories are generated artifacts and are ignored by Git.

## Quick start

### Configure the environment

Use Python 3.12+ and create or synchronize the project environment:

```powershell
uv sync
```

Create a `.env` file with the credentials and model names required by the application and judge:

```text
GROQ_API_KEY=<provider key>
GROQ_MODEL=<application model name>
GROQ_JUDGE_MODEL=<DeepEval judge model name>
```

### Start the application

```powershell
& .\.venv\Scripts\python.exe -m uvicorn app.main:app `
  --host 127.0.0.1 `
  --port 8000
```

The main endpoint is `POST http://127.0.0.1:8000/api/chat`.

### Run the test suites

```powershell
# Full configured test collection
& .\.venv\Scripts\python.exe -m pytest -q

# Deterministic tests only
& .\.venv\Scripts\python.exe -m pytest -q -m "not llm"

# White-box tests
& .\.venv\Scripts\python.exe -m pytest -q test_automation/tests/whitebox

# Black-box tests; the API must already be running
$env:CHATBOT_API_BASE_URL = "http://127.0.0.1:8000"
& .\.venv\Scripts\python.exe -m pytest -q test_automation/tests/blackbox --log-cli-level=INFO

# Prompt-security tests
& .\.venv\Scripts\python.exe -m pytest -q -m security --log-cli-level=INFO
```

Available pytest markers are `llm`, `api`, `blackbox`, `whitebox`, and `security`. For complete commands, logging guidance, and Allure instructions, see [notes.md](notes.md).

## Scope and limitations

The current project focuses on functional AI behavior, agent internals, semantic response quality, public API behavior, and prompt-related security. Performance/load testing, infrastructure security, deployment security, and persistent production conversation storage are outside the current evaluation scope.

Test data should use synthetic student and application information. API keys, `.env` files, production credentials, real student records, and generated reports must not be committed.
