# Codeer Server Concepts

A reference for how the Codeer platform works. Use this to reason about
agent behavior, retrieval issues, and evaluation results.

---

## Knowledge Base (KB)

A KB is a collection of files (markdown, text) organized in a tree of
**KnowledgeNodes** (folders and files). Each file node has a status:

- **READY** — indexed and available for retrieval
- **PROCESSING** — upload accepted, indexing in progress
- **FAILED** — upload or indexing failed

Files are chunked into **ContextChunkRecords**, each with a 3072-dimension
embedding vector stored in an HNSW index for fast similarity search.

### KB query tools (used by the Codeer agent at runtime)

The agent queries KB content using three tools. Understanding how they work
helps diagnose retrieval failures.

#### `list_kb_files`

- **What it does**: Lists files in a KB whose names match a regex pattern.
- **Parameters**: `pattern` (POSIX regex), `tool_instance_id`, `max_results` (default 50, cap 200)
- **Returns**: Matched file names/paths, ordered alphabetically.
- **Use case**: Agent discovers which files exist before doing semantic search.
- **Failure mode**: Bad regex, or agent guesses wrong filename pattern.

#### `retrieve_context_objs`

- **What it does**: Semantic search across KB chunks.
- **Parameters**: `knowledge_node_ids` (scope), `question`, `keywords`, `max_results` (default 5), `filter_to_node_ids` (optional, intersect with discovered files)
- **Returns**: Ranked list of relevant chunks (semantic similarity + reranking).
- **Key behavior**:
  - Combines question + keywords for hybrid search
  - Supports FAQ-reserved items (see Context Object FAQ below)
  - Can be scoped to specific files via `filter_to_node_ids`
- **Failure modes**: Wrong question/keywords, relevant file not in scope, chunk boundaries split the answer.

#### `get_context_obj_lines`

- **What it does**: Fetches a specific line range from a KB file.
- **Parameters**: `knowledge_node_id` (file UUID), `line_start`, `line_end`
- **Returns**: Text content with location metadata.
- **Constraints**: Max 500 lines per call.
- **Use case**: Agent reads surrounding context after finding a relevant chunk.

### Typical retrieval flow

1. Agent calls `list_kb_files` with a pattern to find relevant files
2. Agent calls `retrieve_context_objs` with a question, optionally filtering to discovered files
3. Agent calls `get_context_obj_lines` to read more context from promising results

---

## Context Object FAQ

A mechanism for routing specific questions directly to a canonical KB file.

### How it works

- A FAQ entry pairs a **question** (with its own embedding) with a **ContextObj** (KB file)
- During `retrieve_context_objs`, FAQ embeddings are matched against the user's query
- Matched FAQ items are flagged as `retrieval_route="faq_reserved"` and prioritized in results
- Optional FAQ line ranges reserve chunks that overlap a stable passage in the target file
- This gives retrieval a direct question-to-source signal, bypassing pure semantic similarity
- In CLI KB output, the FAQ target `ContextObj.id` appears as the file node's
  `snapshot_object_id`

### When to use

- The canonical file is already uploaded, attached, and indexed (status: READY)
- The agent's query is reasonable, but semantic search often misses or ranks the target file too low
- A high-value question must reliably land on one source of truth
- The relevant passage has stable line numbers, if using line ranges

### When NOT to use

- Missing KB content (FAQ can't route to what doesn't exist)
- Unclear file structure or bad naming (fix the content first)
- Bad tool-use instructions in the prompt (agent isn't querying at all)
- Rubric/source-of-truth conflicts (human decision needed first)
- Frequently regenerated files with drifting line numbers, unless you are prepared to refresh the ranges

---

## Evaluators

An evaluator is an LLM judge that scores agent responses. Each evaluator has a
**system prompt template** with placeholder variables filled at runtime.

### Template variables

| Variable | Content |
| --- | --- |
| `{input}` | The user's question (eval case input) |
| `{output}` | The agent's generated response |
| `{rubric}` | Per-case evaluation criteria (written by the skill operator) |
| `{expected_output}` | Reference answer (if provided) |
| `{tool_steps}` | Formatted tool-use steps: type, arguments, results |

### What the evaluator does NOT have access to

- The agent's system prompt
- The agent's KB content
- The agent's settings or tool configuration
- Any diagnosis notes or context from the skill operator

This means rubrics must be **self-sufficient** — they carry all the criteria
the judge needs to score correctly.

### Scoring

Default range: 0.0–1.0. A score of 1.0 means the rubric criteria are fully met.
The evaluator outputs a score and a `reason` text explaining the judgment.

### Common evaluator types

- **Content Compliance** — judges _what_ the agent said (factual correctness, completeness, adherence to rules)
- **Style/Tone** — judges _how_ the agent said it (language, formality, empathy, brand voice)

### Tool type identifiers in evaluator context

When an evaluator's template includes `{tool_steps}`, tool calls appear with
these canonical type names:

| Tool type | Meaning |
| --- | --- |
| `consultant_retrieve_context_objs` | Search Knowledge Base |
| `consultant_list_kb_files` | List Knowledge Base Files |
| `consultant_get_context_obj_lines` | Read Knowledge Base File Lines |
| `consultant_search_web` | Search Web |
| `consultant_fetch_web_content` | Fetch Web Page Content |
| `consultant_call_agent` | Call Agent |
| `consultant_request_form` | Request Form |
| `consultant_payment` | Payment |
| `consultant_memory` | Memory |
| `consultant_http_request` | HTTP Request |
| `consultant_generate_image` | Generate Image |

---

## Agent Versions

An agent maintains a version history via **AgentHistory** records.

### Version states

| Status | Meaning |
| --- | --- |
| **DRAFT** | Not live. Created by `codeer agent apply`; a previously published version also returns to DRAFT. |
| **PUBLISHED** | Currently live across all channels. One published version at a time. |

### Key behaviors

- `codeer agent apply` always creates a new DRAFT (auto-forks from current state)
- Publishing makes one version PUBLISHED and resets the previously published version to DRAFT
- Rollback publishes the older version again (non-destructive; nothing is deleted)
- Each version stores: system prompt, tools config, KB attachments, LLM model settings, human-handoff config, version note

### Eval and versions

- `codeer eval run --latest` evaluates the newest draft (default behavior)
- `codeer eval run --history <uuid>` pins evaluation to a specific version
- These are mutually exclusive flags
- `--evaluator <uuid>` is the common path for many cases with one tester
- If no evaluator is supplied, eval runs the assigned case/evaluator pairs

---

## Available Agent Tools

Each agent can have up to 10 tool instances (max 5 Call Agent, max 1 Memory).

| Tool | Purpose |
| --- | --- |
| **Knowledge Base** | Search stable reference documents |
| **Web Search** | Fetch latest public information |
| **Image Generation** | Create visuals from text descriptions |
| **Call Agent** | Hand off to other specialized agents |
| **Request Form** | Collect structured user input |
| **HTTP Request** | Send/fetch data from external APIs |
| **Payment** | Request approved payments before proceeding |
| **Memory** | Keep a Markdown notebook per customer, shared by the workspace's Agents and editable in CRM |
| **Tabular Data** | Query one spreadsheet (CSV/XLSX or Google Sheet) |
| **Text to Speech** | Speak replies with an ElevenLabs voice |

The `unified_tools[].type` values are `knowledge_base`, `web_search`,
`image_generation`, `call_agent`, `request_form`, `http_request`, `payment`,
`memory`, `tabular_data` and `text2speech`. Every tool has `id`, `type`,
optional `name` and `invocation_instruction`; the type-specific fields follow.

| Type | Fields |
| --- | --- |
| `knowledge_base` | `knowledge_node_ids`: KB **file** node IDs, not folders. |
| `tabular_data` | `knowledge_node_id`: one READY CSV/XLSX/Google Sheet file node. Available only when `codeer agent tool-availability` reports `tabular_data.available`. |
| `web_search` | Optional `domain`: comma-separated hosts or http(s) URLs, such as `docs.example.com, example.org`; empty searches the whole web. |
| `image_generation` | `image_model` (required): a `model_id` from `codeer model list --type image`, never a text model. |
| `call_agent` | `agent_id` of a basic Agent in the same workspace, `description` of what it does, optional `version` (a version number; `null` calls whichever version is published). |
| `request_form` | `custom_form_schema` with `id`, `title`, `fields[]`. |
| `http_request` | `http_request` config, below. |
| `payment` | No type-specific fields. Available only when `codeer agent tool-availability` reports `payment.available`; `reason` says why not. |
| `memory` | No type-specific fields. The Agent appends, corrects, deletes, reads and searches the customer's notebook; `MEMORY.md` is shown at the start of each conversation. There is no memory without a customer, so Playground runs have none. Read it with `codeer memory`. |
| `text2speech` | `text2speech`: `voice_id`, `model_id`, optional `language_code`, `output_format`, below. |

#### Text to speech

`voice_id` must be a `voice_id` from `codeer agent tts-voices`: only voices of
the workspace's voice account can speak, and saving an unknown one is refused.
`model_id` (default `eleven_multilingual_v2`) comes from `codeer agent
tts-models`; `language_code` is optional; use one that model lists.
`output_format` defaults to `mp3_44100_128` (prefixes mp3, pcm, opus, ulaw, alaw).

#### HTTP request

`http_request` has `method` (GET/POST/PUT/PATCH/DELETE/HEAD), `url_template`,
`headers` and `query_params` as lists of `{"key", "value"}`, `body.template`
with `{{placeholder}}` inputs (see [HTTP input contracts](http-input-contracts.md))
and `auth`:

| `auth.type` | Required fields |
| --- | --- |
| `none` | — |
| `bearer` | `token` |
| `apiKey` | `api_key`, `api_key_location` (`header` or `query`), `api_key_param_name` |
| `basic` | `username`, `password` |
| `customHeader` | `header_name`, `header_value` |

URLs must be HTTPS; the server refuses plain HTTP except loopback in local
development. Optional `draft_policy` controls whether the tool may run while
Codeer prepares an AI Draft for a person to send: `auto` lets it run,
`approval_required` never runs it there. Unset uses the server default for the
tool kind; changing an existing HTTP tool's request resets it to
`approval_required`. Any tool type can carry `draft_policy`.

## Agent-level settings

| Field | Meaning |
| --- | --- |
| `llm_model` | A `model_id` from `codeer model list --type text`. |
| `llm_model_settings` | Per `model_id`: `temperature` (0–2), `top_p` (>0–1), `max_tokens` (≥1), `thinking` (`minimal`, `low`, `medium`, `high`, `xhigh`, for models that reason). Set `temperature` or `top_p`, not both. |
| `suggested_questions` | At most 3, each ≤200 characters. |
| `response_mode` | `ai`: the Agent answers. `human_only`: the Agent stays silent and people answer every message. |
| `human_handoff` | `enabled`, `handoff_instructions` (when to hand off), `idle_timeout_minutes` (positive; minutes without a reply from the person before the Agent takes the conversation back). |
| `ai_takeover_greeting` | What the Agent says when it takes a conversation back from a person; ≤1000 characters, empty for none. |
| `output_presentation_policy` | `enable_output_presentations`, `allowed_presentation_kinds` (`citation_list`, `card_carousel`, `image_gallery`, `action_panel`, `list_digest`, `status_timeline`, `location_carousel`), `max_items_by_kind` (integer ≥1 per kind), `when_to_use_by_kind` (guidance ≤800 characters per kind). |
| `skills` | Built-in skill IDs from `codeer agent skills`. |
| `attachment_ids` | Files the Agent always has in context, at most 5. |

Where human-handoff notifications go is a workspace notification setting, not
an Agent field; read it with `codeer agent handoff-notifications --agent <id>`.
`codeer agent templates` lists the Agent templates the UI offers and
`--id <template-id>` shows one template's form.

## Human handoff versus Call Agent

Human handoff transfers an eligible external conversation to a person. It is
configured through the versioned agent-level `human_handoff` object rather
than `unified_tools`, and its instructions should state concrete transfer
conditions. An optional `idle_timeout_minutes` must be a positive integer.

Call Agent stays inside the AI workflow and delegates a task to another Codeer
agent. Do not use Call Agent as a substitute when the intended outcome is a
human taking over the conversation.

The human-handoff tool is exposed to evaluation runs and to live
published-agent conversations with a non-empty `external_user_id`. Internal
editor Live Test does not activate human mode.

### Tool configuration

Each tool instance has:

- **When to Use** (`invocation_instruction`): Tells the agent when to invoke this tool. Critical for correctness — a vague instruction leads to missed or spurious tool calls.
- **Tool-specific settings**: KB node IDs, API endpoints, form fields, etc.
- **Instance ID**: Scopes the tool to specific resources (e.g., which KB to search).

### Request Form field types

Valid `type` values for form fields: `shortText`, `longText`, `number`,
`dropdown`, `radio`, `checkbox`, `date`, `file`. Using invalid types (e.g. `"text"`,
`"email"`, `"select"`) causes the UI to render blank.
