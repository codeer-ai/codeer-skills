"""Agent CRUD, versioning, and publishing.

Each function returns the parsed `data` field from the Ninja response envelope.
"""

from __future__ import annotations

from typing import Any, List, Optional

from ._validate import validate_human_handoff, validate_skills, validate_suggested_questions, validate_unified_tools
from .client import CodeerClient


def referenced_knowledge_nodes(tools: list[dict] | None) -> set[str]:
    """Knowledge dependencies from both multi-file search and single-file tables."""
    nodes = set()
    for tool in tools or []:
        if tool.get("type") == "knowledge_base":
            nodes.update(tool.get("knowledge_node_ids") or [])
        elif tool.get("type") == "tabular_data" and tool.get("knowledge_node_id"):
            nodes.add(tool["knowledge_node_id"])
    return nodes


def create(
    client: CodeerClient,
    *,
    workspace_id: str,
    name: str,
    system_prompt: str,
    unified_tools: Optional[List[dict]] = None,
    use_search: bool = False,
    llm_model: Optional[str] = None,
    llm_model_settings: Optional[dict[str, dict[str, Any]]] = None,
    description: Optional[str] = None,
    suggested_questions: Optional[List[str]] = None,
    primary_object_ids: Optional[List[int]] = None,
    attachment_ids: Optional[List[str]] = None,
    human_handoff: Optional[dict[str, Any]] = None,
    skills: Optional[List[str]] = None,
    response_mode: Optional[str] = None,
    ai_takeover_greeting: Optional[str] = None,
    output_presentation_policy: Optional[dict[str, Any]] = None,
) -> dict:
    validated_tools = validate_unified_tools(unified_tools)
    validated_handoff = validate_human_handoff(human_handoff)
    body: dict[str, Any] = {
        "name": name,
        "system_prompt": system_prompt,
        "unified_tools": validated_tools,
        "primary_object_ids": primary_object_ids or [],
        "attachment_ids": attachment_ids or [],
        "use_search": use_search,
        "suggested_questions": validate_suggested_questions(suggested_questions),
    }
    if description is not None:
        body["description"] = description
    if llm_model is not None:
        body["llm_model"] = llm_model
    if llm_model_settings is not None:
        body["llm_model_settings"] = llm_model_settings
    if validated_handoff is not None:
        body["human_handoff"] = validated_handoff
    if skills is not None:
        body["skills"] = validate_skills(skills)
    _add_optional_meta(body, response_mode, ai_takeover_greeting, output_presentation_policy)
    return client.post("/external/agents", json=body)


def update(
    client: CodeerClient,
    agent_id: str,
    *,
    name: str,
    system_prompt: str,
    unified_tools: List[dict],
    use_search: bool,
    version_note: str = "",
    description: Optional[str] = None,
    llm_model: Optional[str] = None,
    llm_model_settings: Optional[dict[str, dict[str, Any]]] = None,
    suggested_questions: Optional[List[str]] = None,
    primary_object_ids: Optional[List[int]] = None,
    attachment_ids: Optional[List[str]] = None,
    human_handoff: Optional[dict[str, Any]] = None,
    skills: Optional[List[str]] = None,
    response_mode: Optional[str] = None,
    ai_takeover_greeting: Optional[str] = None,
    output_presentation_policy: Optional[dict[str, Any]] = None,
) -> dict:
    """PATCH replaces settings and creates a draft; unified_tools is the full list."""
    validated_tools = validate_unified_tools(unified_tools)
    validated_handoff = validate_human_handoff(human_handoff)
    body: dict[str, Any] = {
        "name": name,
        "system_prompt": system_prompt,
        "unified_tools": validated_tools,
        "primary_object_ids": primary_object_ids or [],
        "attachment_ids": attachment_ids or [],
        "use_search": use_search,
        "version_note": version_note,
        "suggested_questions": validate_suggested_questions(suggested_questions),
    }
    if description is not None:
        body["description"] = description
    if llm_model is not None:
        body["llm_model"] = llm_model
    if llm_model_settings is not None:
        body["llm_model_settings"] = llm_model_settings
    if validated_handoff is not None:
        body["human_handoff"] = validated_handoff
    # Omitted keeps the Agent's skills; a skill it keeps stays at its version.
    if skills is not None:
        body["skills"] = validate_skills(skills)
    _add_optional_meta(body, response_mode, ai_takeover_greeting, output_presentation_policy)
    return client.patch(f"/external/agents/{agent_id}", json=body)


def _add_optional_meta(body: dict[str, Any], response_mode, ai_takeover_greeting, output_presentation_policy) -> None:
    """Omitted keeps the Agent's current value on update; the server default on create."""
    for key, value in (("response_mode", response_mode), ("ai_takeover_greeting", ai_takeover_greeting),
                       ("output_presentation_policy", output_presentation_policy)):
        if value is not None:
            body[key] = value


def list_skills(client: CodeerClient) -> list[dict]:
    """Built-in skills an Agent can enable, each with the version a newly enabled skill uses."""
    return client.get("/external/agents/skills")


def skill_ids(agent: dict) -> list[str]:
    """IDs of the built-in skills an Agent or version enables, from its meta."""
    meta = agent.get("meta") if isinstance(agent.get("meta"), dict) else {}
    return sorted(skill["id"] for skill in meta.get("skills") or [] if isinstance(skill, dict) and skill.get("id"))


def get(client: CodeerClient, agent_id: str) -> dict:
    return client.get(f"/external/agents/{agent_id}")


def get_default(client: CodeerClient) -> dict:
    """Read whichever agent ``CODEER_AGENT_ID`` points to (project env).

    Workspace and organization scope come from the API-key virtual user's
    profile. Raises if no ``agent_id`` is in scope.
    """
    if not client.agent_id:
        raise ValueError(
            "No agent_id in scope. Set CODEER_AGENT_ID in .claude/settings.json, "
            "export it in your shell, or pass agent_id explicitly to from_env()."
        )
    return get(client, client.agent_id)


def get_latest_draft_history_id(client: CodeerClient, agent_id: str) -> Optional[str]:
    """Return the id of the most recent unpublished AgentHistory, or None.

    "Most recent" = highest ``version_number`` among ``status == 'draft'``.
    Returns ``None`` if every version has been published (so there's no
    open draft to pin a test against).
    """
    versions = list_versions(client, agent_id)
    drafts = [v for v in versions if v.get("status") == "draft"]
    if not drafts:
        return None
    drafts.sort(key=lambda v: v.get("version_number") or 0, reverse=True)
    return drafts[0].get("id")


def get_latest_history_id(client: CodeerClient, agent_id: str) -> Optional[str]:
    """Return the id of the most recent AgentHistory, draft or published."""
    versions = list_versions(client, agent_id)
    if not versions:
        return None
    versions.sort(key=lambda v: v.get("version_number") or 0, reverse=True)
    return versions[0].get("id")


def list_in_workspace(client: CodeerClient, workspace_id: str) -> list[dict]:
    """List **published** agents in a workspace (drafts are hidden).

    If you need drafts too — which is almost always the case while iterating
    on an agent — use :func:`list_all` with both workspace_id and organization_id.
    """
    return client.get("/external/agents")


def list_all(
    client: CodeerClient,
    *,
    workspace_id: str,
    organization_id: str,
) -> list[dict]:
    """List every agent in a workspace including drafts.

    Both IDs are required — ``GET /agents/all`` returns 400 ``Organization ID
    is required`` if you omit ``oid``. Look up the org for a workspace via
    ``/accounts/me`` → ``profile.workspace_organization_map``.
    """
    return client.get("/external/agents/all")


def list_versions(client: CodeerClient, agent_id: str) -> list[dict]:
    return client.get(f"/external/agents/{agent_id}/versions")


def get_version(client: CodeerClient, agent_id: str, history_id: str) -> dict:
    return client.get(f"/external/agents/{agent_id}/versions/{history_id}")


def check_impact(client: CodeerClient, agent_id: str) -> dict:
    """List downstream agents that call this one. Call before publishing breaking changes."""
    return client.get(f"/external/agents/{agent_id}/impact")


def publish_version(client: CodeerClient, agent_id: str, history_id: str) -> dict:
    """Promote one AgentHistory version to the published runtime version."""
    return client.post(f"/external/agents/{agent_id}/versions/{history_id}:publish", json={})


def list_tts_models(client: CodeerClient) -> list[dict]:
    """ElevenLabs models (and their languages) a text2speech tool can use."""
    return client.get("/external/agents/tool-options/text2speech/models")


def list_tts_voices(client: CodeerClient) -> list[dict]:
    """Voices of the workspace's ElevenLabs account; a text2speech voice_id must be one of them."""
    return client.get("/external/agents/tool-options/text2speech/voices")


def tool_availability(client: CodeerClient) -> dict:
    """Whether payment and tabular_data tools can be enabled in this workspace."""
    return client.get("/external/agents/tool-options/availability")


def list_templates(client: CodeerClient) -> list[dict]:
    return client.get("/external/agents/templates")


def get_template(client: CodeerClient, template_id: str) -> dict:
    return client.get(f"/external/agents/templates/{template_id}")


def handoff_notifications(client: CodeerClient, agent_id: str) -> dict:
    """The Agent's effective handoff notification setting and the workspace destinations."""
    return client.get(f"/external/agents/{agent_id}/handoff-notifications")
