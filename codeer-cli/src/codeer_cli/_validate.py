"""Client-side validation for agent payloads.

These checks exist because the backend's form-schema validator is lenient
(``extra="allow"``) and silently accepts unknown ``type`` strings, which then
render as blank fields in the web builder. Catching the common mistakes here
gives actionable errors before the PATCH/POST round-trip. HTTP input contracts
also need strict configuration checks before a draft is saved.
"""

from __future__ import annotations

from typing import Any, Iterable

from ._http_contracts import validate_http_input_contracts
from .constants import (
    FORM_FIELD_TYPES,
    MAX_CALL_AGENT_TOOLS,
    MAX_MEMORY_TOOLS,
    MAX_TOOLS_PER_AGENT,
    REQUIRED_FORM_FIELD_KEYS,
    UNIFIED_TOOL_TYPES,
)


class ToolValidationError(ValueError):
    """Raised when a unified_tools payload is definitely wrong."""


class HumanHandoffValidationError(ValueError):
    """Raised when a human_handoff payload is definitely wrong."""


def validate_suggested_questions(value: Any) -> list[str]:
    """Match the backend's Agent create/update limits before any write."""
    questions = [] if value is None else value
    if not isinstance(questions, list) or any(not isinstance(q, str) for q in questions):
        raise ValueError("suggested_questions must be an array of strings.")
    if len(questions) > 3:
        raise ValueError("Maximum 3 suggested questions allowed.")
    if any(len(q) > 200 for q in questions):
        raise ValueError("Each suggested question must be 200 characters or less.")
    return questions


def validate_human_handoff(config: Any) -> dict[str, Any] | None:
    """Validate and normalize an optional human-handoff configuration."""
    if config is None:
        return None
    if not isinstance(config, dict):
        raise HumanHandoffValidationError("human_handoff must be an object.")

    allowed_keys = {"enabled", "idle_timeout_minutes", "handoff_instructions"}
    unknown_keys = sorted(set(config) - allowed_keys)
    if unknown_keys:
        raise HumanHandoffValidationError(
            f"human_handoff contains unsupported field(s): {', '.join(unknown_keys)}."
        )

    enabled = config.get("enabled", False)
    if not isinstance(enabled, bool):
        raise HumanHandoffValidationError("human_handoff.enabled must be true or false.")

    timeout = config.get("idle_timeout_minutes")
    if timeout is not None and (type(timeout) is not int or timeout <= 0):
        raise HumanHandoffValidationError(
            "human_handoff.idle_timeout_minutes must be a positive integer or null."
        )

    instructions = config.get("handoff_instructions")
    if instructions is not None and not isinstance(instructions, str):
        raise HumanHandoffValidationError(
            "human_handoff.handoff_instructions must be a string or null."
        )

    return {
        "enabled": enabled,
        "idle_timeout_minutes": timeout,
        "handoff_instructions": instructions,
    }


def validate_unified_tools(tools: Iterable[dict[str, Any]] | None) -> list[dict[str, Any]]:
    """Raise ToolValidationError on invalid payloads; otherwise return the list.

    Validates type strings against the backend enum and walks into
    ``custom_form_schema.fields`` for request_form tools so we catch the
    ``type: "text" | "email" | "select"`` mistake the UI renders as blank.
    """
    tools_list = list(tools or [])
    if len(tools_list) > MAX_TOOLS_PER_AGENT:
        raise ToolValidationError(
            f"{len(tools_list)} tools configured, max allowed is {MAX_TOOLS_PER_AGENT} "
            "(see user-docs/agent-creation/tools/index.md)."
        )

    call_agent_count = sum(1 for t in tools_list if t.get("type") == "call_agent")
    if call_agent_count > MAX_CALL_AGENT_TOOLS:
        raise ToolValidationError(
            f"{call_agent_count} call_agent tools configured, max is {MAX_CALL_AGENT_TOOLS}."
        )

    memory_count = sum(1 for t in tools_list if t.get("type") == "memory")
    if memory_count > MAX_MEMORY_TOOLS:
        raise ToolValidationError(
            f"{memory_count} memory tools configured, max is {MAX_MEMORY_TOOLS}."
        )

    for i, tool in enumerate(tools_list):
        _validate_single_tool(tool, i)

    return tools_list


def _validate_single_tool(tool: dict[str, Any], index: int) -> None:
    prefix = f"unified_tools[{index}]"
    tool_type = tool.get("type")
    if tool_type not in UNIFIED_TOOL_TYPES:
        raise ToolValidationError(
            f"{prefix}.type = {tool_type!r} is not a valid UnifiedToolType. "
            f"Valid values: {sorted(UNIFIED_TOOL_TYPES)}."
        )
    if not tool.get("id"):
        raise ToolValidationError(f"{prefix}.id is required and must be non-empty.")

    if tool_type == "request_form":
        _validate_form_schema(tool.get("custom_form_schema"), prefix)
    elif tool_type == "knowledge_base":
        node_ids = tool.get("knowledge_node_ids")
        if node_ids is None or (isinstance(node_ids, list) and not node_ids):
            raise ToolValidationError(
                f"{prefix}: knowledge_base tool needs non-empty knowledge_node_ids."
            )
    elif tool_type == "tabular_data":
        if not isinstance(tool.get("knowledge_node_id"), str) or not tool["knowledge_node_id"].strip():
            raise ToolValidationError(f"{prefix}: tabular_data tool requires one non-empty knowledge_node_id.")
    elif tool_type == "image_generation":
        if not isinstance(tool.get("image_model"), str) or not tool["image_model"].strip():
            raise ToolValidationError(
                f"{prefix}: image_generation tool requires image_model; list choices with `codeer model list --type image`."
            )
    elif tool_type == "call_agent":
        if not tool.get("agent_id"):
            raise ToolValidationError(f"{prefix}: call_agent tool requires agent_id.")
    elif tool_type == "http_request":
        cfg = tool.get("http_request")
        if not isinstance(cfg, dict) or not cfg.get("method") or not cfg.get("url_template"):
            raise ToolValidationError(
                f"{prefix}: http_request tool requires http_request.method and http_request.url_template."
            )
        try:
            validate_http_input_contracts(cfg.get("body", {}))
        except ValueError as exc:
            raise ToolValidationError(f"{prefix}.http_request.body: {exc}") from None


def _validate_form_schema(schema: Any, prefix: str) -> None:
    if schema is None:
        raise ToolValidationError(
            f"{prefix}: request_form tool requires custom_form_schema "
            "(with title, fields[], ...)."
        )
    if not isinstance(schema, dict):
        raise ToolValidationError(f"{prefix}.custom_form_schema must be an object.")
    fields = schema.get("fields")
    if not isinstance(fields, list) or not fields:
        raise ToolValidationError(
            f"{prefix}.custom_form_schema.fields must be a non-empty list."
        )

    for j, field in enumerate(fields):
        fp = f"{prefix}.custom_form_schema.fields[{j}]"
        if not isinstance(field, dict):
            raise ToolValidationError(f"{fp} must be an object.")
        for key in REQUIRED_FORM_FIELD_KEYS:
            if key not in field or field[key] in (None, ""):
                raise ToolValidationError(
                    f"{fp}.{key} is required and must be non-empty."
                )
        ftype = field.get("type")
        if ftype not in FORM_FIELD_TYPES:
            # The two traps we already hit — surface a hint, not just a rejection.
            hint = ""
            if ftype == "text":
                hint = "  (use 'shortText' for single-line or 'longText' for multi-line)"
            elif ftype == "email":
                hint = "  (there is no 'email' type — use 'shortText' and add placeholder/helpText)"
            elif ftype == "select":
                hint = "  (use 'dropdown' with options=[{value,label}])"
            raise ToolValidationError(
                f"{fp}.type = {ftype!r} is not a valid FormFieldType. "
                f"Valid: {sorted(FORM_FIELD_TYPES)}.{hint}"
            )
        if ftype == "dropdown" or ftype == "radio":
            options = field.get("options")
            if not isinstance(options, list) or not options:
                raise ToolValidationError(
                    f"{fp}: type={ftype!r} requires non-empty options=[{{value,label}}]."
                )


def validate_skills(skills: Any) -> list[str]:
    """Built-in skill IDs, such as pptx; `codeer agent skills` lists them. The server rejects unknown IDs."""
    if not isinstance(skills, list) or not all(isinstance(skill, str) and skill.strip() for skill in skills):
        raise ValueError("skills must be a list of skill IDs, such as [\"pptx\"].")
    return list(dict.fromkeys(skill.strip() for skill in skills))
