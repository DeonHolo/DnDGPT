"""Bounded continuity derived from committed state, without extra storage reads."""
import copy

TEXT_LIMITS = {"scene": 600, "last_player_intent": 600, "last_action": 600,
               "outcome": 600, "pending_decision": 600, "transition": 600}
LIST_FIELDS = {"unresolved_threads", "npc_commitments"}
STRUCTURED_FIELDS = {"scene_card", "obstacles", "developments"}


def _visible_text(value, limit):
    return type(value) is str and bool(value.strip()) and len(value) <= limit


def _cards(rows, maximum, required, optional=None):
    optional = optional or {}
    return (type(rows) is list and len(rows) <= maximum and all(
        type(row) is dict and required.keys() <= row.keys() <= required.keys() | optional.keys()
        and all(_visible_text(item, {**required, **optional}[field]) for field, item in row.items())
        for row in rows))


def valid_scene_card(card):
    if card is None:
        return True
    if type(card) is not dict or not {"title", "paragraphs"} <= card.keys() <= {
            "title", "paragraphs", "glossary", "choices", "results"}:
        return False
    prose = card["paragraphs"]
    glossary = card.get("glossary", [])
    return (
        _visible_text(card["title"], 120)
        and type(prose) is list and 1 <= len(prose) <= 12
        and all(_visible_text(paragraph, 1400) for paragraph in prose)
        and _cards(glossary, 12, {"term": 100, "description": 380}, {"category": 50, "rarity": 16})
        and len({term["term"].casefold() for term in glossary}) == len(glossary)
        and _cards(card.get("choices", []), 5, {"title": 110}, {"description": 250})
        and type(card.get("results", [])) is list and len(card.get("results", [])) <= 6
        and all(_visible_text(result, 180) for result in card.get("results", [])))


def valid_obstacles(obstacles):
    return (type(obstacles) is dict and len(obstacles) <= 80 and all(
        _visible_text(key, 100) and type(row) is dict and row.keys() == {"name", "attempts", "status"}
        and _visible_text(row["name"], 120) and type(row["attempts"]) is int and 0 <= row["attempts"] <= 2
        and row["status"] in ("open", "resolved", "redirected")
        and (row["attempts"] < 2 or row["status"] != "open")
        for key, row in obstacles.items()))


def validate_continuity(value):
    from .engine import fail
    if type(value) is not dict or value.keys() - (TEXT_LIMITS.keys() | LIST_FIELDS | STRUCTURED_FIELDS):
        fail(422, "invalid_continuity", "Unknown continuity field")
    for key, content in value.items():
        if key in TEXT_LIMITS:
            valid = type(content) is str and len(content) <= TEXT_LIMITS[key]
        elif key in LIST_FIELDS:
            valid = (type(content) is list and len(content) <= 8 and
                     all(type(item) is str and len(item) <= 240 for item in content))
        elif key == "scene_card":
            valid = valid_scene_card(content)
        elif key == "obstacles":
            if not valid_obstacles(content):
                fail(422, "invalid_obstacle", "The second attempt must resolve the minor obstacle or open a different route")
            continue
        else:
            valid = _cards(content, 4, {"title": 110, "situation": 280}, {"next_sign": 180})
        if not valid:
            fail(422, "invalid_continuity", "Use the documented scene, choices, glossary and short continuity fields")


def merge_continuity(previous, patch, *, correction=False):
    from .engine import fail
    validate_continuity(patch)
    result = {**previous, **copy.deepcopy(patch)}
    if "obstacles" in patch and not correction:
        obstacles = dict(previous.get("obstacles", {}))
        for key, row in patch["obstacles"].items():
            old = obstacles.get(key)
            if old and (row["attempts"] < old["attempts"] or (old["status"] != "open" and row != old)):
                fail(422, "obstacle_already_resolved", "Keep the saved attempt count and outcome for this minor obstacle")
            obstacles[key] = copy.deepcopy(row)
        # Keep recent closed records. Open obstacles must be resolved or redirected before pruning.
        while len(obstacles) > 80:
            retired = next((key for key, row in obstacles.items()
                            if row["status"] != "open" and key not in patch["obstacles"]), None)
            if retired is None:
                fail(422, "invalid_obstacle", "Close old minor obstacles before adding more")
            del obstacles[retired]
        result["obstacles"] = obstacles
    return result


def short(value, limit=240):
    return value[:limit] if isinstance(value, str) else ""


def resume_brief(state):
    from .campaign_focus import preferences
    note = state.get("continuity", {})
    character = state.get("character", {})
    event = state.get("last_event") or {}
    quests = [row for row in state.get("quest_log", []) if isinstance(row, dict) and
              str(row.get("status", "active")).lower() not in {"completed", "failed", "abandoned"}]
    return {"campaign_id": state["id"], "version": state["version"],
            "campaign_preferences": preferences(state),
            "name": state.get("name", ""), "phase": state.get("phase"),
            "paused": state["paused"], "level_up_freeze": state["level_up_freeze"],
            "current_location": short(state.get("current_location")),
            "fictional_time_seconds": state["fictional_time_seconds"],
            "scene": short(note.get("scene")),
            "last_player_intent": short(note.get("last_player_intent")),
            "last_action": short(note.get("last_action")),
            "outcome": short(note.get("outcome")) or short(event.get("summary")),
            "pending_decision": short(note.get("pending_decision")),
            "transition": short(note.get("transition")),
            "unresolved_threads": [short(item, 160) for item in note.get("unresolved_threads", [])[:4]],
            "npc_commitments": [short(item, 160) for item in note.get("npc_commitments", [])[:4]],
            "additional_threads": max(0, len(note.get("unresolved_threads", [])) - 4),
            "additional_commitments": max(0, len(note.get("npc_commitments", [])) - 4),
            "excerpted_fields": [key for key in TEXT_LIMITS if len(note.get(key, "")) > 240],
            "active_quests": [short(row.get("name") or row.get("title"), 120) for row in quests[:3]],
            "quest_progress": [{"id": row["id"], "done": sum(o.get("status") == "done" for o in row["objectives"] if not o.get("optional")),
                                "required": sum(not o.get("optional") for o in row["objectives"]),
                                "finish": short(row.get("finish_condition"), 160)}
                               for row in quests[:3] if row.get("quest_schema") == 1],
            "event_check_due": bool(state.get("event_tracking", {}).get("check_due")),
            "resources": {key: character[key] for key in ("hp", "hp_max", "mp", "mp_max") if key in character},
            "read_only": True, "continuation_requires_player_action": True,
            "missing_continuity": not bool(note)}


def model_view(state, view="full"):
    """Full mechanics stay available; old logs and world articles are opt-in."""
    from .engine import fail
    if view not in {"full", "turn", "resume"}:
        fail(422, "invalid_campaign_view", "Choose full, turn or resume")
    if view == "resume":
        return {"id": state["id"], "version": state["version"], "resume_brief": resume_brief(state)}
    result = copy.deepcopy(state)
    if view == "turn":
        omitted = {}
        if result.get("continuity", {}).pop("scene_card", None):
            omitted["scene_card"] = "Latest readable scene remains in the dashboard and full save"
        for key, keep in (("world_log", 3), ("generation_ledger", 3)):
            rows = result.get(key, [])
            if len(rows) > keep:
                omitted[key] = len(rows) - keep
                result[key] = rows[-keep:]
        if result.get("world"):
            result["world"] = {"summary": short(result["world"].get("summary"), 1000)}
            omitted["world"] = "Use view=full for established world articles and details"
        result["view"] = "turn"
        result["omitted"] = omitted
    return result
