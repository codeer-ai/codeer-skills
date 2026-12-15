# CLI Command Reference

Use registered `codeer` domain commands only. If an operation is not supported
by the CLI, say that it is not supported by the CLI and stop for user direction.

For local development projects, use [project.md](project.md) as the file and
evidence contract: customer files in `sources/`, curated knowledge in `kb/`,
accepted/pending design in `design/`, editable settings in `agent/` and `evals/`,
reviews/runs/releases at root, and only machine state/profile under `.codeer/`.
Skill modes are conversation routes, not CLI command names.

```bash
codeer init customer-project
codeer status
codeer status --full  # Per-pair contract gaps and complete recorded run
codeer validate
codeer agent bind prod-customer-a-main --agent <id>
codeer agent use prod-customer-a-main
codeer agent bindings
codeer --binding prod-customer-a-main --profile prod-a check
codeer agent pull --agent <id>
codeer eval pull
codeer kb import --local-id manual --kb-id <id> --dry-run
codeer kb import --local-id manual --kb-id <id> --expect <reviewed-token>
codeer kb faq-sync --local-id manual --remote --dry-run
codeer kb faq-sync --local-id manual --keep-local --dry-run
codeer kb faq-sync --local-id manual --keep-local --apply --dry-run
codeer kb faq-sync --local-id manual --reconcile
codeer agent diff --local
codeer agent apply --dry-run
codeer agent apply --expect <reviewed-token>
codeer eval cases-apply --dry-run
codeer eval cases-apply --expect <reviewed-token>
codeer eval snapshot --history <history-id> --out reviews/anchor.json
codeer eval run --history <history-id>
codeer eval export --run-id <run-id> --out-dir reviews/export
codeer agent publish --history <history-id> --dry-run
codeer agent publish --history <history-id> --expect <reviewed-token>
```

Audit metadata and acceptance confirmation formats are in project.md. Run and
publication require current evidence; init/status/validate are offline, and
status queries remote only with `--refresh`. Project KB upload needs stable
`--local-id` and explicit `--kb-id` for reuse; it adds nodes, not replacements.
The remaining legacy input-based manifest examples describe standalone
resource use outside a project. Use stable project design in a bound project.

---

## File lifecycle

Local authored design and remote observations have separate authorities; see
[project.md](project.md). Do not delete local settings after apply: they are the
editable source for the next iteration. Do not overwrite original sources or
prior run/release evidence. `.codeer/deployments/<alias>/state.json` (legacy
`.codeer/state.json`) owns scoped stable IDs and sync
bases. A descriptive batch summary may live in `reviews/`, but completed and
passed status comes from exact run evidence, never a hand-written score table.

## Commands

| Command | Purpose |
| --- | --- |
| `codeer check` | Validate auth, workspace, and agent config |
| `codeer model list` | List active cloud LLM models; use `--type text` for agent models |
| `codeer agent list` | List agents in workspace |
| `codeer agent get` | Get editable agent details; `--history <UUID>` reads an exact version snapshot |
| `codeer agent bind <name> --new-agent/--agent <id>` | Configure one local remote-Agent binding; no remote Agent creation yet |
| `codeer agent use <name>` / `agent bindings` | Select/list local Agent bindings; offline, does not select credentials |
| `codeer --binding <name> --profile <profile> …` | One binding/connection for this invocation; actual API/workspace/Agent scope must match |
| `codeer eval tester-fork --tester <local-id>` | Preview/expect new Tester and reconnect only this Agent's mapped Cases; source unchanged |
| `codeer kb upload --fork …` | Separate KB/files locally mapped to this binding; FAQ and Agent reference switch follow separately |
| `codeer clean --dry-run` / `clean --expect <token>` | Offline referenced-history protection and exact completed-history reclamation |
| `codeer clean --keep <path> --reason <text>` | Persist manual retention; separate from cleanup preview/apply |
| `codeer agent adopt` | Preview and adopt selected remote fields or retain local proposals; no remote mutations |
| `codeer agent attachment` | Upload a declared original with byte readback; unknown identity blocks retries |
| `codeer kb bind` | Explicit source-file → node-ID mapping and text adoption; preserves original files |
| `codeer eval delivery` | Selected formal evidence export or offline `--verify`; excludes deployment state |
| `codeer agent apply` | Create or update agent (always creates a new DRAFT version) |
| `codeer agent diff` | Show diff between versions |
| `codeer agent versions` | List version metadata; use `get --history` for snapshot content |
| `codeer agent impact` | Check downstream agents affected by this agent |
| `codeer agent skills` | List built-in skill IDs for the `skills` field |
| `codeer agent tts-models` / `tts-voices` | List text2speech `model_id`/`language_code` and `voice_id` choices |
| `codeer agent tool-availability` | Whether `payment` and `tabular_data` tools can be enabled here |
| `codeer agent templates` | List Agent templates; `--id` shows one template's form |
| `codeer agent handoff-notifications --agent <id>` | Where the Agent's human-handoff notifications go |
| `codeer agent publish` | Publish an approved agent version |
| `codeer kb list` | List knowledge bases in workspace |
| `codeer kb export` | Export available KB file snapshot contents to local Markdown files |
| `codeer kb upload` | Create/reuse KB + upload files + poll until indexed |
| `codeer kb node-rename` | Rename a KB root, folder, or file node |
| `codeer kb node-delete` | Delete a KB root, folder, or file node and descendants |
| `codeer kb crawl-create` | Create a website-crawler KB folder |
| `codeer kb crawl-update` | Update a website crawl target |
| `codeer kb crawl-state` | Read website crawl state for a crawler folder |
| `codeer kb crawl-sync` | Start a website crawl sync job |
| `codeer kb crawl-cancel` | Cancel the active website crawl job |
| `codeer kb crawl-failures` | List failed pages for a website crawl job |
| `codeer kb faq-list` | List Context Object FAQ entries |
| `codeer kb faq-get` | Read one Context Object FAQ entry |
| `codeer kb faq-create` | Create a question-to-KB-file FAQ route |
| `codeer kb faq-update` | Update a Context Object FAQ question or target file |
| `codeer kb faq-delete` | Delete a Context Object FAQ entry |
| `codeer eval list` | List eval cases for an agent |
| `codeer eval label-list` | List workspace eval case labels |
| `codeer eval label-create` | Create a reusable eval case label |
| `codeer eval label-update` | Rename or recolor an eval case label |
| `codeer eval label-delete` | Delete an eval case label and clear associations |
| `codeer eval case-update` | Update one eval case by UUID, including `input` |
| `codeer eval case-delete` | Delete one eval case by UUID |
| `codeer eval evaluators` | List evaluators in workspace |
| `codeer eval evaluator-create` | Create an evaluator, optionally with a judge model override |
| `codeer eval evaluator-update` | Update an evaluator or reset its judge model to the system default |
| `codeer eval run` | Trigger assigned case/evaluator pairs, poll, print non-perfect analysis |
| `codeer eval export` | Project `--run-id`: JSON run export; Agent/version path: CSV + JSON + summary MD |
| `codeer eval cases-apply` | Bulk-create/update eval cases with per-evaluator rubrics |
| `codeer eval rubrics` | Read assigned per-(case, evaluator) rubrics |
| `codeer eval rubrics-apply` | Apply rubric edits (pairs with `eval rubrics`) |
| `codeer eval reconcile` | Read-only audit: compare local manifest vs server state |
| `codeer history list` | List conversation histories for an agent |
| `codeer history create` | Create a real persisted conversation history through the published agent |
| `codeer history send` | Append one or more turns to an existing persisted history |
| `codeer history negative-feedback` | Surface turns with negative feedback |
| `codeer history conversations` | Read a specific conversation history |
| `codeer history ai-drafts` | Export every paginated AI Draft lifecycle record returned for a History |
| `codeer memory list` | List customers with memory (Copilot only), newest first, with file names and sizes |
| `codeer memory get` | Print one customer's memory files with their text |
| `codeer memory export` | Write many customers' memory files to a directory for analysis |

---

## Safe CLI-first workflow

When the repository source is unavailable, use the installed CLI as the full
interface contract:

```bash
codeer check --json
codeer model list --type text
codeer agent list
codeer agent get <agent-id> --full
codeer kb list
codeer eval list --agent <agent-id>
codeer eval evaluators
```

Before any server mutation, preview the intended write:

```bash
codeer agent apply --payload agent/settings.json --dry-run
codeer eval cases-apply --dry-run  # Configured project design
# Standalone legacy manifest (explicitly outside project scope):
codeer --outside-project eval cases-apply --agent <agent-id> --cases evals/legacy-cases.json --dry-run
codeer eval rubrics-apply --rubrics evals/rubrics.draft.json --dry-run
codeer eval label-create --name "Routing" --color "#0969da" --dry-run
codeer kb upload --dir kb --name "Product KB" --dry-run
codeer kb node-rename --node-id <node-id> --name "New Name" --dry-run
codeer kb node-delete --node-id <node-id> --dry-run
codeer kb crawl-create --url "https://docs.example.com" --folder-name "Docs" --dry-run
codeer kb faq-create --context-object-id <snapshot-object-id> --question "..." --dry-run
codeer agent publish --agent <agent-id> --version <n> --dry-run
```

Apply within the user's confirmed scope after reviewing the concrete summary.
Reuse existing authorization for the same content/scope; ask for material changes.

Approval follows server-state effects, not HTTP methods: registered CLI reads
of eval results and rubrics use POST internally but remain read-only. An eval
run, history send, or crawl sync creates server state and needs explicit
approval. One approved bounded operation covers its internal requests.

## `codeer model list` and agent model selection

List the active text models before creating or updating an agent:

```bash
codeer model list --type text
codeer model list --type text --full
codeer model list --type text --out reviews/observations/models.json
```

Use the returned `model_id` verbatim as the agent payload's `llm_model`.
`--full` adds modalities, pricing, and creation metadata to stdout; `--out`
writes the complete server response while keeping stdout compact.

`codeer agent apply` also accepts a versioned agent-level handoff config:

```json
{
  "human_handoff": {
    "enabled": true,
    "idle_timeout_minutes": null,
    "handoff_instructions": "Hand off when the user asks to speak to a person."
  }
}
```

`idle_timeout_minutes` must be a positive integer or `null`. Human handoff is
available in evaluation runs and live published-agent conversations with a
non-empty `external_user_id`; internal editor Live Test does not activate it.

List the built-in skills with `codeer agent skills`. `codeer agent apply`
turns them on and off with the complete list of skill IDs, such as
`{"skills": ["pptx"]}`; `[]` turns all off and omitting `skills` keeps them.
A kept skill stays at its version; a newly enabled one uses the newest.

## Agent option discovery

These reads list the values the web UI offers, so a payload uses real choices
(see [tool fields](concepts.md#available-agent-tools)):

```bash
codeer model list --type image       # image_generation image_model
codeer agent tts-voices --language zh # text2speech voice_id, with gender/accent/language labels
codeer agent tts-models              # text2speech model_id and its language_code values
codeer agent tool-availability       # {"payment": {"available", "reason"}, "tabular_data": {"available"}}
codeer agent templates --locale zh-TW
codeer agent templates --id <template-id>
codeer agent handoff-notifications --agent <agent-id>
```

`tts-voices` prints `voice_id`, name, category, labels and verified language
codes; `--out` keeps the complete response including preview URLs. Only these
voices can speak; the server refuses to save another `voice_id`. When the
voice service is not configured these commands return an error; report it
instead of inventing IDs. `handoff-notifications` shows the Agent's effective
setting and the workspace's destinations without secrets; changing them is done
in the web UI.

Outside a project, `agent apply --agent-id` sends every `codeer agent schema`
field the payload contains. It fills omitted fields the server would otherwise
clear (`unified_tools`, `use_search`, `suggested_questions`, `attachment_ids`,
`primary_object_ids`, `description`) from the current Agent; other omitted
settings stay as they are.

## `codeer kb export`

Export one file directly from the content endpoint:

```bash
codeer kb export \
  --node-id <file-node-id> \
  --file kb/guide.md
```

Or recursively export a folder or KB root:

```bash
codeer kb export \
  --node-id <folder-or-kb-root-node-id> \
  --dir kb/ \
  --out reviews/observations/kb_export_manifest.json
```

`--file` and `--dir` are mutually exclusive. Single-file mode calls
`GET /external/knowledge-bases/files/{node_id}/content` once and writes the
returned text to the exact requested path. Folder mode recursively preserves
KB folders and calls that endpoint for every descendant file. It keeps `.md`
and `.markdown` filenames; other folder-export names receive an additional
`.md` suffix because the endpoint returns processed text rather than original
binary bytes. Every file is requested regardless of indexing status. When the
endpoint returns text for a non-READY file, the CLI exports it and records the
status in the manifest. A `null` content response is skipped and produces a
non-zero exit status.

Existing target files block the export before content is written. Use
`--overwrite` only when replacing those local exports is intended. `--out`
writes the full per-file manifest while stdout remains compact unless `--full`
is passed.

## KB node rename/delete

Knowledge Base roots, folders, and files are all KnowledgeNodes. Use
`node-rename` and `node-delete` when you already know the node id from
`codeer kb list` or `codeer kb files`.

```bash
codeer kb node-rename --node-id <node-id> --name "New Name" --dry-run
codeer kb node-delete --node-id <node-id> --dry-run
```

`node-delete` deletes the target node and all descendants. Always show the
dry-run output to the user and wait for approval before rerunning without
`--dry-run`.

## Custom evaluator judge models

Use a model ID from `codeer model list --type text` to override the system
default judge model for a custom evaluator. Preview each mutation first:

```bash
codeer eval evaluator-create \
    --name "Correctness" \
    --system-prompt-template-file evaluator-prompt.txt \
    --judge-model <model-id> \
    --dry-run

codeer eval evaluator-update \
    --evaluator <evaluator-id> \
    --judge-model <model-id> \
    --dry-run
```

On update, omitting both judge-model flags leaves the current override
unchanged. To clear the override and return to the system default, explicitly
use:

```bash
codeer eval evaluator-update \
    --evaluator <evaluator-id> \
    --clear-judge-model \
    --dry-run
```

Dry-run output reports `judge_model.action` as `set`, `unchanged`,
`use_system_default` (create without an override), or
`clear_to_system_default`. `--judge-model` and `--clear-judge-model` are
mutually exclusive on update.

## Eval case labels

Eval case labels are reusable workspace objects. Use them to tag cases by
coverage slice, such as `routing`, `pricing`, or `out-of-scope`. They are
separate from the manifest's legacy `label` field, which is only a local
review/display name.

Label commands always use the active API-key workspace and do not accept a
workspace override. Switch CLI profiles before running them against another
workspace.

Typical workflow:

```bash
codeer eval label-list
codeer eval label-create --name "routing" --color "#0969da" --dry-run
codeer eval case-update --case <case-id> --label-ids <label-id> --dry-run
```

For bulk case manifests, use either existing IDs:

```json
{
  "label": "routing-basic-001",
  "labels": ["routing"],
  "label_ids": ["12"],
  "input": "...",
  "rubrics": {"<evaluator-id>": "..."}
}
```

`labels` is resolved by name against workspace labels. If a manifest references
new label names, run `codeer eval cases-apply --create-labels --dry-run` to
preview creating them and assigning them to cases. After approval, rerun without
`--dry-run`.

## `codeer agent impact` and `publish`

Check downstream dependencies before publishing changes that could affect
agent-to-agent calls:

```bash
codeer agent impact --agent <agent_id>
```

Publish only after the eval loop is complete and the user approves the
specific target version:

```bash
codeer agent publish --agent <agent_id> --version <n> --dry-run
codeer agent publish --agent <agent_id> --version <n>
```

You can pass `--history <agent_history_id>` instead of `--version <n>` when
the exact `AgentHistory` UUID is known.

## `codeer kb crawl-*` commands

Website crawler commands create and manage website-backed KB folders through
the API-key external endpoints.

| Command | Purpose |
| --- | --- |
| `codeer kb crawl-create --url URL [--folder-name NAME] [crawler flags] --dry-run` | Preview crawler folder creation |
| `codeer kb crawl-update --target-id ID --url URL [crawler flags] --dry-run` | Preview crawler target update |
| `codeer kb crawl-state --folder-id UUID` | Read target/job state for a crawler folder |
| `codeer kb crawl-sync --target-id ID --dry-run` | Preview starting a sync job |
| `codeer kb crawl-cancel --target-id ID --dry-run` | Preview cancelling the active job |
| `codeer kb crawl-failures --job-id ID [--status CSV]` | Inspect failed pages |

Crawler flags for `crawl-create` and `crawl-update`:

| Flag | `crawl_config` key | Notes |
| --- | --- | --- |
| `--limit N` | `limit` | Maximum pages to crawl; backend accepts 1-5000 |
| `--max-depth N` | `maxDepth` | Maximum crawl depth; backend accepts 1-10 |
| `--include-path PATH` | `includePaths` | Repeatable clean path pattern; supports `*` wildcard |
| `--exclude-path PATH` | `excludePaths` | Repeatable clean path pattern; supports `*` wildcard |
| `--allow-subdomains` | `allowSubdomains` | Allow subdomains of the start URL host |
| `--allow-external-links` | `allowExternalLinks` | Allow links outside the start URL host |
| `--ignore-query-parameters` / `--use-query-parameters` | `ignoreQueryParameters` | Whether query strings create distinct pages |
| `--ignore-sitemap` / `--use-sitemap` | `ignoreSitemap` | Whether sitemap discovery is skipped |
| `--only-main-content` / `--include-page-chrome` | `onlyMainContent` | Whether to strip navigation/footer/page chrome |
| `--config-json JSON` | raw `crawl_config` | Advanced escape hatch; explicit flags override matching JSON keys |

For `includePaths` and `excludePaths`, pass clean path patterns rather than
raw regex. The backend encodes non-ASCII path segments and converts patterns to
Firecrawl regex. Plain paths match the exact path and children
(`/cart` matches `/cart/checkout` but not `/cartoon`). `*` matches the rest of
the encoded path, regex metacharacters are treated literally, and `\*` means a
literal star. Quote wildcard paths in the shell, e.g.:

```bash
codeer kb crawl-create \
    --url https://example.com/docs \
    --include-path "/docs*" \
    --exclude-path "/docs/private*" \
    --limit 250 \
    --max-depth 3 \
    --dry-run
```

After user approval, rerun the same mutation command without `--dry-run`.

## `codeer kb faq-*` commands

Context Object FAQ links a representative question to a canonical KB file, with
optional line ranges for routing to a stable passage inside that file.
Use it only after confirming the file is uploaded, attached, and `READY`, and
semantic retrieval is missing that file despite a reasonable query.

The FAQ target is the file node's `snapshot_object_id`, shown by:

```bash
codeer kb files --kb-id <kb-id>
```

Commands:

| Command | Purpose |
| --- | --- |
| `codeer kb faq-list [--context-object-id ID]` | List FAQ routes |
| `codeer kb faq-get <faq-id>` | Inspect one FAQ route |
| `codeer kb faq-create --context-object-id ID --question TEXT [--range START_LINE:START_COLUMN-END_LINE:END_COLUMN] --dry-run` | Preview creation |
| `codeer kb faq-update <faq-id> [--context-object-id ID] [--question TEXT] [--range START_LINE:START_COLUMN-END_LINE:END_COLUMN] --dry-run` | Preview update |
| `codeer kb faq-delete <faq-id> --dry-run` | Preview deletion |

After user approval, rerun the same mutation command without `--dry-run`.
Repeat `--range` to reserve multiple passages. Ranges must include both line and
column positions so the Codeer UI can map them onto rendered Markdown. On
update, supplied ranges replace the FAQ's existing ranges.

---

## `codeer history list` flags

| Flag | Type | Default | Description |
|---|---|---|---|
| `--agent` | string | — | Filter by agent ID. |
| `--user` | string | — | Filter by external user ID. |
| `--feedback` | string | — | Filter by feedback state (`positive`, `negative`, or `any`). |
| `--has-ai-drafts` | flag | false | Only return histories with at least one AI Draft. |
| `--exclude-users` | string | — | Comma-separated external user IDs to exclude. |
| `--version` | integer | — | Filter by agent version. |
| `--limit` | integer | `50` | Maximum histories returned in this page. |
| `--offset` | integer | `0` | Histories to skip before returning this page. |
| `--full` | flag | false | Print the full response instead of the compact view. |
| `--out` | path | — | Write JSON to a file. |

Pagination is caller-controlled. Start with `--limit 50 --offset 0`; if the
page contains 50 histories and the task needs broader coverage, continue with
`--offset 50`, then `100`, and so on. Stop on a page shorter than `limit` or
when the evidence scope is sufficient. Do not fetch all pages by default, and
do not interpret a first-page miss as proof that no matching history exists.

When supported by the server, each compact History row also reports
`ai_draft_count`, `dismissed_draft_count`, `regenerated_draft_count`,
`applied_draft_count`, and `sent_from_ai_draft_count`.

## `codeer history ai-drafts` flags

Reads `GET /api/v1/external/histories/{id}/ai-drafts` and follows every server
page. Standard output is a bounded structural lifecycle summary without
generated, operator, customer, or tool text; use `--out` whenever full evidence
matters.

| Flag | Type | Default | Purpose |
| --- | --- | --- | --- |
| `history_id` | integer | **required** | Persisted History ID |
| `--out` | path | — | Write all draft records, refinement signals, outcomes, tool activities, proposed actions, and correlated delivery |
| `--full` | boolean | false | Require `--out` and opt into bounded sensitive text previews on stdout |

```bash
codeer history ai-drafts <history_id> \
    --out sources/history/<collection-id>/ai-drafts-<history_id>.json
```

The artifact preserves generated content, `generation_instruction`,
`dismiss_reason`, `dismiss_feedback`, `refinement_source_draft_id`, lifecycle
outcomes, tool activities, proposed actions, operator attribution, and the
actual correlated delivery when present. These fields are observed improvement
signals. They do not by themselves establish the correct Agent change; compare
them with the customer context, History parts, successful behavior to protect,
and the accepted Agent design. The artifact is marked
`snapshot_consistency: best-effort`: duplicate IDs and count changes fail the
export, but the server provides no revision token, so field mutations during
pagination cannot be detected.

## `codeer history conversations` flags

Reads persisted content from the workspace-editor management endpoint
`GET /api/v1/external/histories/{id}/messages` and follows all pages
automatically. Standard output is a bounded part summary that omits tool
arguments and results; use `--out` whenever completeness matters.

| Flag | Type | Default | Purpose |
| --- | --- | --- | --- |
| `history_id` | integer | **required** | Persisted history ID |
| `--out` | path | — | Write every persisted part allowed by the selected export contract |
| `--full` | boolean | false | Require `--out` and include longer stdout previews |
| `--client-visible` | boolean | false | Use the external client-owner Chat V2 contract instead of the management export |
| `--user` | string | — | Required with `--client-visible`; the external user identity for that contract |

```bash
codeer history conversations <history_id> \
    --out sources/history/<collection-id>/history-<history_id>.json
```

The management artifact uses `history-parts-v1` and includes persisted
tool-call/tool-return payloads, metadata, attachments, and feedback. It
intentionally excludes system prompts and provider raw traces. A missing part
does not prove that a tool was not executed. The management route requires a
workspace-editor key and never silently falls back to the client-visible route.

---

## `codeer history create` flags

Creates a real persisted chat history by calling the API-key external chat
endpoints. This uses the agent's **published** version. It cannot pin an
unpublished draft `AgentHistory` unless the server API gains support for that.

| Flag | Type | Default | Purpose |
| --- | --- | --- | --- |
| `--agent` | string | `CODEER_AGENT_ID` | Agent ID |
| `--title` | string | first message prefix | Conversation title |
| `--user` | string | — | `external_user_id` to associate with the history |
| `--message` | string, repeatable | **required** | User turn to send, in order |
| `--timeout` | float | `240` | Per-message Chat V2 SSE read timeout in seconds |
| `--out` | path | — | Write complete message and conversation details to a file |

Example:

```bash
codeer history create \
    --agent <agent_id> \
    --title "Seed conversation" \
    --user "eval-seed@example.com" \
    --message "First user turn" \
    --message "Follow-up user turn" \
    --timeout 240
```

The command uses Chat V2 with `stream: true`. The output includes `history_id`,
conversation group/part IDs, and a history URL. Keep those IDs when turning a
real conversation into follow-up eval cases later.

Success requires `response.completed`. If the stream times out, reports
`response.failed`, or disconnects before completion, read the history before
retrying. The server may already have persisted the turn.

## `codeer history send` flags

Appends turns to an existing persisted history. It resolves the agent and
external user from history metadata unless explicitly overridden. Like
`history create`, it uses the agent's **current published version**; it does not
continue with an older or unpublished `AgentHistory` version.

| Flag | Type | Default | Purpose |
| --- | --- | --- | --- |
| `history_id` | integer | **required** | Existing persisted history ID |
| `--agent` | string | history metadata, then `CODEER_AGENT_ID` | Agent ID fallback/override |
| `--user` | string | history metadata | `external_user_id` fallback/override |
| `--message` | string, repeatable | **required** | User turn to append, in order |
| `--timeout` | float | `240` | Per-message Chat V2 SSE read timeout in seconds |
| `--out` | path | — | Write complete message and conversation details to a file |

```bash
codeer history send <history_id> \
    --message "Use the recommended options" \
    --timeout 240
```

The command sends each turn with `stream: true` and requires
`response.completed`. On a timeout, `response.failed`, or early disconnect,
inspect `codeer history conversations <history_id>` before retrying. The write
may already have created the turn.

---

## `codeer memory` commands

Agents with the Memory tool keep one Markdown notebook per customer: `MEMORY.md`
(shown to the Agent at the start of each conversation) plus optional topic
files. All Agents of a workspace share it. These commands read it and exist only
inside Codeer Copilot, for the workspace of the page the user is on. Codeer
refuses them (403) elsewhere, on workspaces the user cannot edit, and on
workspaces that mask customer identity. Memory cannot be changed here; staff
edit it on the customer's CRM page.

| Command | Flags | Output |
|---|---|---|
| `codeer memory list` | `--search TEXT` (name, alias, email, external user ID or memory text), `--history-id ID` (customers in that History), `--limit` (default `50`, max `200`), `--offset`, `--out` | `{total, offset, clients[]}`; each client has `client_user_id`, `name`, `external_user_id`, `updated_at` and `files[]` of `{name, chars}`, no text |
| `codeer memory get <client_user_id>` | `--file NAME`, `--out` | The customer and `files[]` of `{name, content, updated_at}`, `MEMORY.md` first |
| `codeer memory export --dir DIR` | `--search`, `--history-id`, `--max-clients` (default `200`) | Writes `DIR/<client_user_id>/<file>` and `DIR/index.json`; prints counts |

To analyze memory across customers, export it and read the files rather than
printing each one:

```bash
codeer memory list --limit 20
codeer memory export --dir sources/memory --max-clients 200
```

`--max-clients` bounds the export; raise it deliberately, and say how many
customers the analysis covered. Memory is what Agents wrote, not verified fact:
quote it as the Agent's notes. A memory tool step in a History records only
which file changed, so read the file itself for its current text.

## `codeer eval run` flags

Project runs pin exact version, pair and trigger-result identities. New evidence
contract 2 runs can resolve input/rubric from their fingerprinted snapshot;
output/tool_steps remain dynamic result evidence. Legacy records are not upgraded
in place. Offline `codeer eval inspect-run --run-id <id>` reports recorded and
derived evidence states with the source hash, without network calls, writes,
quality judgment or publication clearance. `codeer status --human` is optional
readable offline guidance; default status JSON remains the machine interface.

| Flag | Type | Default | Purpose |
| --- | --- | --- | --- |
| `--agent` | string | **required** | Agent ID |
| `--history` | string | — | Pin eval to a specific version (AgentHistory UUID) |
| `--latest` | flag | **default behavior** | Auto-select newest version |
| `--cases` | string | all | Comma-separated case UUIDs to run |
| `--evaluator` | string | assigned pairs | One evaluator UUID; common path for many cases with one tester |
| `--evaluators` | string | assigned pairs | Comma-separated evaluator UUIDs |
| `--poll-timeout` | int | 900 | Polling timeout in seconds |
| `--out` | string | — | Write results JSON to this path |

`--history` and `--latest` are mutually exclusive. If neither is passed,
the CLI uses the newest AgentHistory.

If `--evaluator` or `--evaluators` is supplied, the CLI runs the requested
cases with those evaluator IDs. If no evaluator is supplied, the CLI uses
external rubric batches to find case/evaluator pairs with configured rubrics.
Internally, runs should be triggered through the external eval runs endpoint
and grouped by evaluator. Do not call legacy internal trigger endpoints from
the public CLI.

For an audited baseline or comparison, resolve discovery to an explicit
`--history <agent_history_id>` before running. For a project run, use
`codeer eval export --run-id <run_id> --out-dir <directory>` to refresh/export
the captured exact result IDs as `<run_id>.json`. This is a server read, not
offline inspection or table export; it does not produce CSV/summary Markdown.
For current contract-2 runs, canonical `passed`/`failed`/`stale` bytes remain
unchanged; other statuses may be updated. Follow the
[batch evidence rules](project.md#batch-reviews-and-project-entry) before refresh.

The separate table-export path can read a specified Agent version with
`codeer eval export --agent <agent_id> --version <evaluated_version_number>
--out-dir reviews/observations/eval_table/`, preserving focused `--cases` and
`--evaluators` selections when used. Verify the export's history ID and result
IDs against the original `eval run --out` artifact before pinning. Neither
default-latest nor `--published` identifies an immutable prior run; even the
same version can have newer results after a rerun. This path produces CSV, JSON
and mechanical summary Markdown; these are not semantic assessment reports.

---

## Server links

After any step that creates or modifies server state, output the relevant
Codeer web link so the user can verify visually. Construct URLs from
`CODEER_API_BASE` (the same origin as the API).

| After | Link |
| --- | --- |
| Creating or updating an agent | `{CODEER_API_BASE}/workspaces/{workspace_id}/agents/{agent_id}` |
| Applying eval cases or rubrics | `{CODEER_API_BASE}/workspaces/{workspace_id}/agents/{agent_id}?tab=evaluation` |
| Running eval | `{CODEER_API_BASE}/workspaces/{workspace_id}/agents/{agent_id}?tab=evaluation` |
| Viewing a conversation history | `{CODEER_API_BASE}/workspaces/{workspace_id}/histories/{history_id}` |
| Listing agents in workspace | `{CODEER_API_BASE}/workspaces/{workspace_id}?tab=edit-agents` |
| KB uploads | `{CODEER_API_BASE}/knowledge-base` |
