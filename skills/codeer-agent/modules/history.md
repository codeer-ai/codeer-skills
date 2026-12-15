# History Analysis

Analyze production conversations to drive continuous improvement. Enter through
observe for collection and candidate findings, then improve for a confirmed repair.

Before analyzing behavior, recover the relevant established design basis using
the shared [source rules](../reference/agent-design.md#discover-and-ground-the-design).
`design/agent-design.md` consolidates the intended scenario,
outcome, guardrails, and decision policies. When optional
`design/query_distribution.csv` or
`design/query_examples.csv` artifacts exist and the analysis concerns
demand, allocation, or drift, read them as well. For a legacy Agent without a
Agent design, use applicable explicit instructions or designated sources;
surface unresolved intent before making claims that depend on it. Observed
settings or conversations cannot fill that normative gap. The absence of an optional Query
Distribution is not a gap unless the requested decision requires one.

---

## Step 0 — Define the improvement outcome

Before broad sampling or coding, establish from the request, accepted design
evidence, and available operational context what outcome this analysis is meant
to improve. Reuse stable journey outcomes and guardrails from the accepted
Agent design, but do not assume that they fully specify the current
research question. Ask the user only about unresolved choices that would
materially change the analysis. Define only what the current decision needs:

- the primary outcome and any secondary outcomes or guardrails;
- the customer intention, population, or entry-condition stratum in scope;
- the observation horizon, such as one response, one task, multiple Histories,
  a work object, or a longitudinal user outcome;
- observable success, failure, acceptable alternative, and missing-evidence
  handling;
- the decision this analysis must inform and what result could change it; and
- whether the work is descriptive, diagnostic, predictive, or intended to
  support a later causal test.

Choose the analysis unit after defining the outcome. Conversation, exchange,
semantic Episode, customer task, History, work object, user, and cohort are
candidate units rather than one mandatory hierarchy. Use the minimum unit that
can observe both the outcome and the Agent decisions that may affect it. When a
semantic Episode boundary is itself inferred, keep the underlying messages and
Tool events available so uncertain segmentation does not become hidden fact.

Apply an outcome-relevance gate before adding a field, profile, category, or
coding dimension. Keep it only when it helps select an Agent decision, measure
or explain an outcome, support a fair comparison, protect a material
guardrail, or drive a named Agent design, Eval, settings, Tool, KB, handoff, or
experiment decision. Otherwise omit it.

---

## Step 1 — Pull production data

Not all channels provide explicit feedback (thumbs up/down). Conversation
history is the primary source of truth.

```bash
codeer history list --agent <agent_id> --limit 50 --offset 0
```

When the decision specifically concerns AI-assisted operator replies, narrow
the page and retain the returned lifecycle counts:

```bash
codeer history list --agent <agent_id> --has-ai-drafts --limit 50 --offset 0
```

Treat this as the first page, not automatically as the complete result set. Do
not fetch every page by default. Continue only when the task needs broader
coverage—for example, a complete audit, a frequency/distribution estimate, a
specified time window, or enough examples to support a conclusion.

If the page contains exactly `limit` histories and broader coverage is still
needed, request the next page by increasing `offset` by `limit`:

```bash
codeer history list --agent <agent_id> --limit 50 --offset 50
```

Repeat as needed. Stop when a page contains fewer than `limit` histories or
when the evidence scope is sufficient for the task. Never treat absence from
the first page as absence from all history. When reporting findings, state how
many histories and pages were inspected and, when relevant, the covered date
range.

### Negative feedback first

Start with flagged turns where feedback is available:

```bash
codeer history negative-feedback --agent <agent_id>
```

Negative feedback and other failure signals provide an enriched diagnostic
sample, not a representative denominator. When the analysis claims demand,
frequency, ordinary success, or association with an outcome, also define a
representative or explicitly stratified sample and state its selection frame.
Use failure and protection cases in parallel for mechanism discovery and Eval
creation without presenting their share as the production rate.

### Export AI Draft improvement evidence

For each selected History, export every paginated AI Draft lifecycle record
returned separately from the conversation parts:

```bash
codeer history ai-drafts <history_id> \
    --out sources/history/<collection-id>/ai-drafts-<history_id>.json
```

The saved artifact follows every page and preserves generated content,
refinement ancestry, generation instructions, dismiss reasons and feedback,
outcomes, tool activities, proposed actions, and correlated actual delivery.
It is marked `snapshot_consistency: best-effort` because the server does not
provide a revision token; rerun if a consistent point-in-time read matters.
Default stdout contains structural flags and counts only. Use `--full --out`
only when bounded sensitive text previews are intentionally needed.
Use these as observations: identify what the operator requested, rejected,
accepted, edited, and actually sent. A field being absent means that signal was
not recorded; it is not evidence that no improvement was needed. Do not turn a
single edit or dismissal into a global Agent rule without a plausible decision
mechanism and protection evidence.

### Then browse conversations

For channels without feedback signals, export the persisted management parts
before analyzing them. Standard output is deliberately a bounded preview and
must not be treated as the complete history:

```bash
codeer history conversations <history_id> \
    --out sources/history/<collection-id>/history-<history_id>.json
```

Read the saved JSON selectively. It follows every page of the
`history-parts-v1` management contract and includes persisted tool
calls/results, attachments, feedback, and metadata. It does not include system
prompts or provider raw traces; missing parts do not prove non-execution.
Preserve the raw artifact when extracting eval cases because summaries are
navigation aids, not evidence of absence. Use
`--client-visible --user <external_user_id>` only when the external
client-owner Chat V2 view is the evidence actually needed.

To continue an existing persisted history after the user approves the write:

```bash
codeer history send <history_id> --message "Follow-up question" --timeout 240
```

This uses the agent's current published version through Chat V2 structured SSE
with `stream: true`. It only reports success after `response.completed`. If it
times out, returns `response.failed`, or disconnects early, export and inspect
the history before retrying because the turn may already have been persisted.

### Read customer memory

When the Agent has the Memory tool, what it remembered about a customer often
explains a reply. In Copilot, read the customers of one History, or export many
for a pattern across customers:

```bash
codeer memory list --history-id <history_id>
codeer memory get <client_user_id>
codeer memory export --dir sources/memory/<collection-id> --max-clients 200
```

Memory is the Agent's own notes and can be stale or wrong; treat it as evidence
of what the Agent believed, not of what the customer said. Copilot cannot change
it; recommend a CRM edit or an instruction change instead.

### Parallel partition protocol

Use sub-agents only after Step 0 has fixed the analysis outcome, population,
observation horizon, analysis unit, sampling frame, and outcome-relevant coding
dimensions. The parent Agent should export the required conversations once and
assign immutable local files or explicit History IDs; workers must not pull
different ad hoc pages or redefine the population. Give every worker the
accepted Agent design revision and applicable Agent/version and KB
snapshot fingerprints in addition to the shared analysis design and assigned
conversation evidence.

Choose partitions that preserve the question being answered:

- stratified samples or cohorts for comparative outcome analysis;
- disjoint History or task batches for a large common coding job;
- failure-enriched and successful-protection samples for mechanism discovery;
  or
- distinct accepted scenarios or established portfolio groups when their
  decision policies can be analyzed independently.

Do not assign one worker per message or let each worker invent its own taxonomy.
When coding judgment is consequential, give workers a small shared calibration
slice and the same coding guide before they analyze disjoint partitions. Count
the shared slice only once. If calibration exposes a material disagreement,
resolve the definition or inspect more evidence before scaling the partition.

Each worker must report its assigned selection frame, units inspected, covered
date range when relevant, observations, supporting and challenging examples,
mechanism hypotheses, likely owner, sampling limits, and useful next evidence.
No worker may infer population frequency from its shard unless that shard's
sampling design supports the estimate.

The parent Agent reconciles duplicate histories, calibration differences,
cross-partition patterns, and conflicting explanations. Re-read the underlying
conversation evidence for disputed high-consequence findings. Preserve
successful patterns and denominator limits in the synthesis rather than
combining worker conclusions by majority vote.

---

## Step 2 — Analyze entry conditions and Agent decisions

Use two explanatory axes around the accepted analysis outcome:

1. **Observable user entry condition** — the current intention, stated goal
   specificity, supplied context, existing work object, journey or readiness
   state, urgency, constraints, risk, authority, and only evidence-supported
   operational profiles that can change correct handling.
2. **Agent decision policy** — the decision point, evidence available at that
   point, missing information and consequence of error, chosen answer, question,
   retrieval, recommendation, draft, Tool, validation, action, or handoff
   policy, and a plausible alternative policy.

Entry conditions are context the Agent must adapt to, not a way to assign the
Agent's responsibility back to the user. Separate what existed before the
Agent acted from what the Agent could observe and from what happened afterward.
Do not infer personality, motivation, sophistication, or another latent profile
from wording unless the evidence supports it and the distinction has a named
decision use.

Action verbs such as `answer`, `ask`, `retrieve`, `draft`, `execute`, or
`handoff` are useful trace labels but not complete improvement findings. Analyze
the policy at the level that can guide a later change: under what observable
condition the Agent chose the move, why an alternative may have been more
appropriate, what immediate state changed, and which accepted outcome or
guardrail the difference may affect.

Treat user correction, continuation, abandonment, reuse, feedback, and return
as observed behavior, outcome evidence, mediators, or sampling signals. Do not
equate them with quality or stop the diagnosis there. Trace backward to the
Agent decision that may have enabled or impeded the target outcome, while
preserving meaningful alternative explanations.

Classify outcome-anchored findings as:

- **Failures** — an Agent decision or result violated the accepted outcome,
  guardrail, source truth, Tool contract, or hard boundary;
- **Improvement opportunities** — the Agent may have chosen a less effective
  policy despite remaining technically acceptable; and
- **Successful patterns** — an Agent decision appears to advance or protect
  the outcome and needs protection from regressions.

### Map findings to accepted scenario coverage

For each actionable Agent improvement that proceeds to Eval coverage, map the
finding to the accepted core scenario, an accepted expansion, or an established
portfolio group. If it does not fit, decide whether it is an Eval variant whose
handling is already clear or a behaviorally distinct scenario that first needs
Agent design acceptance. Do not create a new category merely to file the
finding, and do not force descriptive demand, outcome, fairness, selection, or
product observations into the Agent Eval taxonomy when they have not passed the
Actionability Gate.

### Separate evidence from diagnosis

Do not translate a finding directly into a prompt rule or other fix. Record:

- the observed behavior and its user or business consequence;
- where the behavior diverged from the intended outcome;
- related successes or failures that support or challenge the same mechanism;
- the strongest current mechanism hypothesis and meaningful uncertainty.

Group findings by shared behavioral mechanism when evidence supports it, not
only by surface topic. A single finding may still expose a structural defect;
multiple examples are useful evidence, not a prerequisite for diagnosis.

When an accepted Agent design is available, distinguish two decisions:

- **Implementation divergence** — the desired behavior is already clear, but
  the current settings, KB, Tools, handoff, retrieval, or platform behavior did
  not implement it.
- **Agent design improvement** — the current implementation may match the accepted
  design, but the evidence suggests a different customer-guidance behavior
  would create a materially better experience, or the design is too
  ambiguous to decide.

Do not infer the design from current settings or eval rubrics when the
accepted design context is unavailable. Surface the gap for user confirmation.

### Actionability gate

Before presenting an item as an Agent improvement finding, make the following
ideas reviewable in the clearest format for the task:

- the target outcome, relevant population or intention, and guardrails;
- the observable entry condition and Agent decision point;
- the action policy the Agent followed and the successful, failed, or
  counterfactual alternative;
- the immediate observed effect and meaningful alternative explanations;
- the strongest mechanism hypothesis and its evidence limits;
- a modifiable behavioral treatment candidate stated at a reusable policy
  level rather than as production wording;
- the likely owner, such as the Agent design, system prompt, Tool policy,
  KB, retrieval, handoff, evaluator, UI, or platform; and
- the reproduction, generalization, boundary, protection, production, or
  experimental evidence needed next.

This is a coverage lens, not a required report schema. If the evidence does not
identify a decision point, alternative policy, treatment candidate, or
testable downstream use, retain the observation as descriptive product,
demand, or selection evidence rather than calling it an Agent improvement.
The likely owner is provisional until Eval Debug or Repair Planner reads the
complete evidence and configuration.

### Scenario coverage and optional query-distribution analysis

Compare observed customer intentions, starting states, constraints, decision
points, and risks with the accepted Agent design. Distinguish:

- **Eval variant or example gap** — the accepted scenario and decision policy
  already apply, but a meaningful phrasing, disclosure order, input state, or
  boundary is not covered;
- **scenario candidate** — an observable difference changes the appropriate
  outcome, next move, required evidence, Tool, handoff, consent, or risk policy
  and may justify expanding the Agent design;
- **eval-portfolio gap** — the accepted Agent design already determines
  correct handling, but reviewed cases do not cover it adequately; and
- **individual behavior evidence** — a conversation exposes a failure or
  success without supporting a frequency conclusion.

Use [query-distribution.md](query-distribution.md) only when the selected
history scope and current decision justify a demand, weighted-allocation,
capacity, hot-path, or drift model. Treat the conversation or customer task as
the unit rather than counting messages. State the inspected channels, date
range, population, selection criteria, and material sampling limits. When an
accepted distribution exists, **distribution drift** means meaningful new
evidence changes a customer task, journey state, demand band, risk level, or
target case allocation.

One failure, negative conversation, or first-page sample normally creates an
Eval probe or scenario candidate, not a Query Distribution. Never copy raw
sensitive conversations into canonical design artifacts.

### Tool usage analysis

Separate trace facts from normative judgments. Trace facts include the Tool
selected, arguments, result, error, latency, repetition, and whether the result
was referenced. Judgments such as whether the Agent should have called the
Tool, chose the best route, stopped at the right time, used the result
correctly, or advanced the task require a policy, reference trajectory,
external end state, or explicit human rubric.

Look for decision-policy patterns in tool behavior:

- Is a tool being called too often? (e.g. 13 KB calls for a simple question)
- Is a tool being skipped when it should be used?
- Are tool queries effective or are they missing relevant content?
- What observable evidence gap justified the call, what decision or work
  object did the result change, and what stopping condition applied?

### Identify unserved scenarios and useful probes

Find specific user query patterns that the current eval suite doesn't cover.
When the accepted design already determines correct handling, these become
candidate Eval cases. When handling would materially differ, treat them as
candidate Agent design expansions and obtain acceptance before changing
runtime behavior. When a mechanism remains uncertain, identify paraphrases,
nearby boundaries, or successful contrasts that could distinguish the
plausible causes. A single clear probe can proceed to
[eval-cases.md](eval-cases.md). When the finding raises a broader keep, merge,
retire, allocation, representativeness, or evaluator-design decision, route it
first to [eval-portfolio.md](eval-portfolio.md).

---

## Step 3 — Present and prioritize

Present observations separately from inferences. Include evidence, consequence,
mechanism hypothesis, uncertainty, successful patterns to protect, and any
Actionability Gate treatment candidate. Make clear whether each item is a
description, selection or demand signal, Agent improvement hypothesis,
supported implementation divergence, or causal conclusion. Recommend which
scenarios or finding groups need investigation or new cases without prescribing
a settings patch from the surface symptom. When an optional distribution is created or
revised, show the sample scope, evidence limits, and before/after model
separately from behavioral findings. Let the user pick which findings or
scenario groups to work on and in what order.

---

## Step 4 — Choose the follow-on path

After the user chooses priorities, keep scenario coverage, optional demand
analysis, design, and implementation decisions distinct.

### Optional Query Distribution creation or update

Use [query-distribution.md](query-distribution.md) only when a named downstream
decision requires it. For a one-off estimate, report the evidence scope,
uncertainty, and conclusion without creating canonical artifacts. When later
decisions need a reusable model, present the complete new model or revision and
obtain user acceptance before creating or replacing
`design/query_distribution.csv` or
`design/query_examples.csv`. Then:

1. update target case allocation and example coverage when warranted;
2. revise `design/agent-design.md` only when the new demand model
   changes the appropriate customer experience or a stable risk policy; and
3. change Agent Settings, KB, or Tools only after any design revision is
   accepted and expressed in eval cases.

A distribution-only creation or update may end with
[eval-portfolio.md](eval-portfolio.md) maintenance and no runtime Agent change.

### Implementation divergence against an unchanged design

Transition to **eval-cases**:

- Each distinct failure behavior → a representative reproduction case where
  the current agent should fail
- Each successful pattern → a case that must keep passing
- Each unserved input whose handling is already clear → a new case for coverage;
  route a behaviorally distinct scenario to Consultative Customer Guidance
  first
- Each uncertain mechanism → only the generalization, boundary, or contrast
  probes needed to distinguish the plausible causes

Run Static Audit. Run a focused pre-change eval on the current published
version only when it reduces diagnostic uncertainty or provides a needed
comparison. If existing evidence already establishes the defect and a new run
adds no decision value, preserve the prior configuration and evidence, explain
the omission, and proceed to Repair Planner and an approved repair. Verify the
changed behavior afterward without claiming an unmeasured before/after effect.
When a pre-change run is useful, pin its exact target and selection:

```bash
codeer eval run \
    --agent <agent_id> --history <published_history_id> \
    --cases <focused_case_ids> --evaluator <evaluator_id> \
    --out reviews/observations/eval_results.json
```

Export the pre-change results and pin them so they survive the improvement
cycle:

```bash
codeer eval export --agent <agent_id> --version <evaluated_version_number> \
    --cases <focused_case_ids> --evaluators <evaluator_id> \
    --out-dir reviews/observations/eval_table/
```

Resolve `<evaluated_version_number>` from the run's `published_history_id`,
even if a newer DRAFT or published version now exists. Verify version, selection,
and result IDs using [eval-cases.md](eval-cases.md#step-3--static-preflight-and-full-sweep).
Before changing the Agent, pin original result IDs and exact Agent/version,
Tester and judge context using the
[batch evidence rules](../reference/project.md#batch-reviews-and-project-entry).
Link `passed`, `failed` or `stale` project runs with their raw-file SHA-256;
for other statuses save one original `run.json` byte snapshot and hash before
diagnosis, repair or refresh, since export can overwrite the canonical record.
For standalone observations or missing supporting artifacts, save the necessary
original results and matched export under `reviews/evidence/<date>-pre-change/`.
Preserve existing archives and reuse verified unchanged pins. Comparison evidence
must be fixed, but needs neither whole-tree copies nor an optional pin prompt.

The audit must verify the exact version, sources, settings, cases, rubrics,
evaluators, and assignments. New reproduction cases should fail; protection
cases should pass. These results are evidence, not the scope or wording of the
eventual change. Then hand off to **eval-debug** for causal findings and to
**repair-planner** when accepted findings warrant an implementation or eval
change.

### Intentional Agent design improvement

Before drafting a runtime repair:

1. Use the shared [confirmation rules](../reference/agent-design.md#confirmation-and-progressive-revision)
   to compare established and proposed behavior and resolve material new
   choices. Apply [consultative-guidance.md](consultative-guidance.md) only for
   query-led guidance. Carry forward clear instructions without reapproval.
2. Persist the accepted `design/agent-design.md`, then update or
   add acceptance cases and rubrics. They should express the revised behavior
   and protect still-valid successful patterns.
3. Run Static Audit. Test the focused cases against the current published Agent
   when the result will inform the repair or comparison; otherwise preserve the
   prior configuration and sufficient existing evidence and explain why the
   known mismatch does not need another run. Project runs require current
   audit clearance; resolve blockers rather than bypassing that gate. Expected failures under the new
   design do not prove the old Agent violated the old design.
4. Hand the accepted design and available pre-change evidence to **repair-planner**,
   then use the owning modules for Agent Settings, KB, Tools, handoff, or other
   approved changes.
5. Re-run Static Audit, the focused impact set, and the covering regression for
   confirmed acceptance/protection scope before any publish decision; account
   explicitly for exploratory/unresolved assignments.
