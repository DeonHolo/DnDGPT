"""ChatGPT adjudicates; this module stores bounded, owned, retry-safe records."""
from __future__ import annotations

import copy
import json
import math
import uuid

from .engine import fail, identifier, public_state, safe_event
from .rules import ATTRIBUTES, EQUIPMENT_SLOTS, derived
from .storage import canonical
from .version import RULES_VERSION
from .standard_rules import PROFILE, starting_resources, uses_standard_rules, class_kit_check
from .game_profiles import SOVEREIGN_LAWS, uses_sovereign_laws
from . import records

COLLECTIONS = {"abilities", "conditions", "summons", "enemies", "inventory", "supplies",
               "quest_log", "world_log", "generation_ledger"}
TEXT_FIELDS = {"name", "current_location", "opening_preview", "notes"}
OBJECT_FIELDS = {"world", "creation", "advancement", "funds", "continuity", "sovereignty"}
CHARACTER_TEXT = {"name", "class_name", "rarity", "title", "background", "biography", "appearance", "story_summary",
                  "ancestry", "ancestry_description"}
CHARACTER_NUMBERS = {"level", "xp", "xp_total", "xp_next", "scene_counter", "attribute_points",
                     "skill_points", "talent_points", "hp", "hp_max", "mp", "mp_max", "sta",
                     "sta_max", "defense", "physical_defense", "magical_defense", "initiative",
                     "movement", "movement_meters", "movement_mm", "def", "carry_capacity_kg"}
CHARACTER_OBJECTS = {"class_details", "talent_web", "progression"}
CHAT_OPERATIONS = {"confirm_chat_character": (), "start_chat_adventure": (),
                   "correct_chat_state": ("changes", "reason")}


def number(value, name, low=0, high=1000000000):
    if type(value) is not int or not low <= value <= high:
        fail(422, "invalid_chat_update", f"{name} must be an integer in {low}..{high}")


def text(value, name, maximum=20000, nullable=False):
    if nullable and value is None:
        return
    if type(value) is not str or len(value) > maximum:
        fail(422, "invalid_chat_update", f"{name} must be text of at most {maximum} characters")


def bounded_json(value, depth=0, field=""):
    if depth > 12:
        fail(422, "invalid_chat_update", "Record nesting exceeds 12 levels")
    if type(value) is dict:
        if len(value) > (10000 if field in {"award_ledger", "event_ledger", "source_receipts"} else 500) or any(type(k) is not str or len(k) > 128 for k in value):
            fail(422, "invalid_chat_update", "Invalid object keys")
        for key, item in value.items():
            bounded_json(item, depth + 1, key)
    elif type(value) is list:
        if len(value) > 1000:
            fail(422, "invalid_chat_update", "A list exceeds 1000 entries")
        for item in value:
            bounded_json(item, depth + 1)
    elif type(value) is str:
        text(value, "record text", 50000)
    elif value is not None and type(value) not in (bool, int, float):
        fail(422, "invalid_chat_update", "Records must contain JSON values")
    elif (type(value) is int and abs(value) > 10**12 or
          type(value) is float and (not math.isfinite(value) or abs(value) > 10**12)):
        fail(422, "invalid_chat_update", "Non-finite or oversized number")


def validate_changes(changes, *, allow_empty=False):
    if type(changes) is not dict or not changes and not allow_empty:
        fail(422, "invalid_chat_update", "changes must be a nonempty object")
    bounded_json(changes)
    if len(canonical(changes).encode()) > 250000:
        fail(422, "invalid_chat_update", "A change batch exceeds 250000 bytes")
    allowed = TEXT_FIELDS | OBJECT_FIELDS | {"character", "equipment", "fictional_time_seconds",
                                           "level_up_freeze", "upsert", "remove", "replace",
                                           "spend_evolution_credit", "event_transition", "sovereign_awards",
                                           "sovereign_development", "spend_sovereign_evolution", "sovereign_battle", "life_updates",
                                           "campaign_preferences", "spend_personal_upgrades", "personal_power_exception"}
    if set(changes) - allowed:
        fail(422, "protected_field", "Unknown or server-controlled state field")
    for key in TEXT_FIELDS & changes.keys():
        text(changes[key], key)
    for key in OBJECT_FIELDS & changes.keys():
        if type(changes[key]) is not dict:
            fail(422, "invalid_chat_update", f"{key} must be an object")
    if "continuity" in changes:
        from .continuity import validate_continuity
        validate_continuity(changes["continuity"])
    if "campaign_preferences" in changes:
        from .campaign_focus import validate_preferences
        validate_preferences(changes["campaign_preferences"])
    if "fictional_time_seconds" in changes:
        number(changes["fictional_time_seconds"], "fictional_time_seconds", high=10**12)
    if "level_up_freeze" in changes and type(changes["level_up_freeze"]) is not bool:
        fail(422, "invalid_chat_update", "level_up_freeze must be boolean")
    ch = changes.get("character", {})
    if type(ch) is not dict or set(ch) - (CHARACTER_TEXT | CHARACTER_NUMBERS | CHARACTER_OBJECTS | {"attributes"}):
        fail(422, "invalid_chat_update", "Unknown character field")
    for key in CHARACTER_TEXT & ch.keys():
        text(ch[key], key, nullable=key in {"title", "background"})
    for key in CHARACTER_NUMBERS & ch.keys():
        number(ch[key], key, 1 if key in {"level", "xp_next"} else 0)
    for key in CHARACTER_OBJECTS & ch.keys():
        if type(ch[key]) is not dict:
            fail(422, "invalid_chat_update", f"{key} must be an object")
    if "attributes" in ch:
        if type(ch["attributes"]) is not dict or set(ch["attributes"]) - (set(ATTRIBUTES) | {"AGI"}):
            fail(422, "invalid_chat_update", "Unknown attribute")
        if {"AGI", "DEX"} <= ch["attributes"].keys():
            fail(422, "invalid_chat_update", "Use one Dexterity attribute key")
        for key, value in ch["attributes"].items():
            number(value, key, 1, 1000000)
    if "equipment" in changes:
        equipment = changes["equipment"]
        if type(equipment) is not dict or set(equipment) - set(EQUIPMENT_SLOTS):
            fail(422, "invalid_chat_update", "Unknown equipment slot")
        for value in equipment.values():
            if value is not None and (type(value) is not str or not 1 <= len(value) <= 128):
                fail(422, "invalid_chat_update", "Equipment must reference an inventory ID or null")
    for operation in ("upsert", "remove", "replace"):
        groups = changes.get(operation, {})
        if type(groups) is not dict or set(groups) - COLLECTIONS:
            fail(422, "invalid_chat_update", "Unknown collection")
        for rows in groups.values():
            if type(rows) is not list:
                fail(422, "invalid_chat_update", "Collection changes must be lists")
            ids = []
            for row in rows:
                key = row if operation == "remove" else row.get("id") if type(row) is dict else None
                if type(key) is not str or not 1 <= len(key) <= 128 or not key.strip():
                    fail(422, "invalid_chat_update", "Each record needs a stable 1..128 character id")
                if operation != "remove":
                    for field in ("name", "rarity", "group", "activation", "status", "status_reason", "simple", "description", "flavor_text", "pov", "pov_source"):
                        if field in row:
                            text(row[field], field)
                    for field in ("evolutions", "imprints"):
                        if field in row and (type(row[field]) is not list or any(type(child) is not dict for child in row[field])):
                            fail(422, "invalid_chat_update", f"{field} must be a list of records")
                ids.append(key)
            if len(set(ids)) != len(ids):
                fail(422, "invalid_chat_update", "Duplicate record IDs in a collection batch")
    if set(changes.get("replace", {})) & (set(changes.get("upsert", {})) | set(changes.get("remove", {}))):
        fail(422, "invalid_chat_update", "Do not replace and edit the same collection")


def merge_world(before, patch):
    result = copy.deepcopy(before)
    for key, value in patch.items():
        result[key] = (merge_world(result.get(key) if type(result.get(key)) is dict else {}, value)
                       if type(value) is dict else copy.deepcopy(value))
    return result


def apply_changes(state, changes, *, correction=False, completing=False, event_receipt=None, dice=None):
    validate_changes(changes, allow_empty=completing)
    projected = copy.deepcopy(state)
    from .campaign_focus import apply_preferences
    apply_preferences(state, projected, changes)
    if set(changes) == {"campaign_preferences"} and not completing:
        # Preferences alone cannot advance time, migrate powers or release a pause/freeze.
        if len(canonical(projected).encode()) > 2000000:
            fail(422, "invalid_chat_update", "Saved record exceeds 2000000 bytes")
        return projected
    for key in TEXT_FIELDS | OBJECT_FIELDS | {"fictional_time_seconds", "level_up_freeze"}:
        if key in changes:
            if (key in {"world", "sovereignty"} or key == "creation" and
                    state.get("game_id") == "sovereign-system") and not correction:
                projected[key] = merge_world(projected.get(key, {}), changes[key])
            elif key == "continuity":
                from .continuity import merge_continuity
                projected[key] = merge_continuity(state.get(key, {}), changes[key], correction=correction)
            else:
                projected[key] = copy.deepcopy(changes[key])
    for key, value in changes.get("character", {}).items():
        if key == "attributes":
            attributes = projected["character"][key]
            values = dict(value)
            # New campaigns use DEX. Existing saves keep their recorded key.
            target = "DEX" if "DEX" in attributes else "AGI"
            alias = "AGI" if target == "DEX" else "DEX"
            if alias in values:
                values[target] = values.pop(alias)
            attributes.update(values)
        else:
            projected["character"][key] = copy.deepcopy(value)
    projected["equipment"].update(changes.get("equipment", {}))
    for group, rows in changes.get("replace", {}).items():
        projected[group] = copy.deepcopy(rows)
    for group, rows in changes.get("upsert", {}).items():
        records = {row["id"]: row for row in projected[group]}
        for row in rows:
            records[row["id"]] = {**records.get(row["id"], {}), **copy.deepcopy(row)}
        projected[group] = list(records.values())
    for group, ids in changes.get("remove", {}).items():
        projected[group] = [row for row in projected[group] if row["id"] not in ids]
    laws = uses_sovereign_laws(state)
    if laws and "creation" in changes:
        from .sovereign_laws import SAVED_BOARD_SETUP, merge_selection_boards
        old_creation = state["creation"]
        if projected["creation"].get("setup_version") != old_creation.get("setup_version"):
            fail(422, "protected_field", "Keep the campaign's recorded creation format")
        if old_creation.get("setup_version", 1) >= SAVED_BOARD_SETUP and "selection_boards" in changes["creation"]:
            projected["creation"]["selection_boards"] = merge_selection_boards(
                old_creation.get("selection_boards", []), changes["creation"]["selection_boards"])
    if not laws:
        from .sovereign_play import apply_play
        apply_play(state, projected, changes, correction)
        if (not correction and state.get("phase") == "adventure" and set(changes) == {"creation"} and
                set(changes["creation"]) <= {"sovereign_growth", "sovereign_growth_reason"}):
            # An explicit future-rate preference changes neither earned rewards nor pause/time.
            return projected
    from .quests import apply_quests
    from .world_events import apply_tracking
    apply_quests(state, projected, changes, correction)
    if laws:
        from .sovereign_laws import validate
        validate(state, projected, changes, correction)
        if set(changes) == {"creation"} and set(changes["creation"]) == {"selection_policy"}:
            if len(canonical(projected).encode()) > 2000000:
                fail(422, "invalid_chat_update", "Saved record exceeds 2000000 bytes")
            return projected  # Offer preferences do not alter a paused creature or advance time.
    else:
        from .sovereignty import apply_sovereignty
        from .personal_powers import apply_personal_powers
        apply_sovereignty(state, projected, changes, correction, dice)
        apply_personal_powers(state, projected, changes, correction)
    from .campaign_life import apply_life
    apply_life(state, projected, changes, correction)
    if not correction and (not laws or "event_transition" in changes):
        apply_tracking(state, projected, changes, event_receipt)
    ch = projected["character"]
    if uses_standard_rules(projected) and state["phase"] == "character_draft" and "attributes" in changes.get("character", {}):
        for maximum, value in starting_resources(ch["attributes"]).items():
            if maximum not in changes["character"]:
                resource = maximum.removesuffix("_max")
                ch[resource] = min(value, ch[resource] + max(0, value - ch[maximum]))
                ch[maximum] = value
    if uses_standard_rules(projected) and {"sta", "sta_max"} & changes.get("character", {}).keys():
        fail(422, "unsupported_resource", "Standard characters use HP and MP")
    for resource in (key for key in ("hp", "mp", "sta") if key in ch):
        if ch[resource] > ch[resource + "_max"]:
            fail(422, "invalid_chat_update", f"{resource} exceeds its recorded maximum")
    inventory = {row["id"] for row in projected["inventory"]}
    if any(item is not None and item not in inventory for item in projected["equipment"].values()):
        fail(422, "invalid_chat_update", "Equipped items must exist in inventory")
    if not correction:
        if state["level_up_freeze"] and projected["level_up_freeze"] and changes.get("level_up_freeze", True) and projected["fictional_time_seconds"] != state["fictional_time_seconds"]:
            fail(423, "advancement_frozen", "Fictional time is frozen during advancement")
        if projected["fictional_time_seconds"] < state["fictional_time_seconds"]:
            fail(422, "time_reversal", "Use an approved correction to move fictional time backwards")
        if state["phase"] != "adventure" and projected["fictional_time_seconds"] != 0:
            fail(423, "adventure_not_authorized", "No fictional time before adventure authorization")
        if state["phase"] == "ready" and not completing and changes.keys() - {"opening_preview", "world", "notes", "current_location", "campaign_preferences"}:
            fail(423, "character_confirmed", "Review a correction to change a confirmed character before play")
        if state["phase"] == "adventure" and state["paused"]:
            fail(423, "paused", "Resume explicitly or review a correction while paused")
    if len(canonical(projected).encode()) > 2000000:
        fail(422, "invalid_chat_update", "Saved record exceeds 2000000 bytes")
    return projected


def complete_creation(state, outfit_receipt=None):
    """The player's completed creation choices commit directly, without another approval."""
    if state["phase"] not in {"character_draft", "ready"}:
        fail(409, "wrong_phase", "Creation is already complete")
    ch = state["character"]
    if not ch["name"].strip() or not ch["class_name"].strip() or ch["class_name"] == "Unassigned":
        fail(422, "incomplete_character", "Save the chosen name and class")
    laws = uses_sovereign_laws(state)
    if not laws and not str(ch.get("background") or "").strip():
        fail(422, "incomplete_character", "Save the chosen background")
    if not ch.get("story_summary", "").strip():
        fail(422, "incomplete_story", "Write Your story from the selected build and public world facts in this save")
    if not state["opening_preview"].strip():
        fail(422, "opening_required", "Prepare the first scene in this save")
    if uses_standard_rules(state):
        missing = class_kit_check(state)["missing"]
        if missing:
            fail(422, "incomplete_class_kit", "Complete the class kit: " + ", ".join(missing))
        allocation = state.get("creation", {}).get("outfitting", {})
        if type(allocation) is not dict:
            fail(422, "starting_equipment_required", "Save the outfitting allocation as an object")
        plans = [r["result"] for r in (outfit_receipt or {}).get("results", []) if r["kind"] == "outfitting"]
        if not plans or plans[0]["class_rarity"] != ch["rarity"]:
            fail(422, "starting_equipment_required", "Draw the class-budgeted starting outfit once before completing creation")
        ids = allocation.get("item_ids", [])
        items = {item["id"]: item for item in state["inventory"]}
        if (type(ids) is not list or len(ids) != 4 or any(type(key) is not str for key in ids)
                or len(set(ids)) != 4):
            fail(422, "starting_equipment_required", "Save four distinct starting equipment IDs under creation.outfitting.item_ids")
        for key, planned in zip(ids, plans[0]["items"]):
            item = items.get(key, {})
            if (item.get("rarity") != planned["rarity"] or not str(item.get("name", "")).strip()
                    or key not in state["equipment"].values()
                    or (planned.get("slot") and state["equipment"].get(planned["slot"]) != key)
                    or not any(item.get(field) for field in ("effects", "stats", "mechanics", "mechanics_display"))):
                fail(422, "starting_equipment_required", "Equip each planned item at its recorded tier with its actual effects")
    if state["level_up_freeze"]:
        fail(423, "advancement_frozen", "Resolve pending advancement choices")
    if laws:
        from .sovereign_laws import complete
        complete(state)
    else:
        from .sovereignty import complete_sovereign
        complete_sovereign(state)
    state["phase"], state["paused"] = "adventure", False


def apply_lifecycle(state, kind, payload):
    if state.get("mode") != "chat":
        fail(422, "chat_mode_required", "This action is only for a fresh chat-led game")
    if kind == "confirm_chat_character":
        if state["phase"] != "character_draft":
            fail(409, "wrong_phase", "Character is already confirmed")
        ch = state["character"]
        if not ch["name"].strip() or ch["class_name"] == "Unassigned" or not ch["class_name"].strip():
            fail(422, "incomplete_character", "Prepare the character and class before confirmation")
        if uses_standard_rules(state):
            missing = class_kit_check(state)["missing"]
            if missing:
                fail(422, "incomplete_class_kit", "Complete the class kit before confirmation: " + ", ".join(missing))
        state["phase"] = "ready"
    elif kind == "start_chat_adventure":
        if state["phase"] != "ready" or not state["opening_preview"].strip():
            fail(409, "opening_required", "Confirm the character and prepare an opening preview first")
        if state["level_up_freeze"]:
            fail(423, "advancement_frozen", "Resolve advancement before starting the adventure")
        if uses_sovereign_laws(state):
            from .sovereign_laws import SAVED_BOARD_SETUP
            if state["creation"].get("setup_version", 1) >= SAVED_BOARD_SETUP:
                fail(422, "use_direct_start", "Save the accepted Sovereign build and begin the adventure in the same chat update")
        state["phase"], state["paused"] = "adventure", False
    elif kind == "correct_chat_state":
        text(payload.get("reason"), "reason", 2000)
        if not payload["reason"].strip():
            fail(422, "invalid_chat_update", "A correction needs a reason")
        state.update(apply_changes(state, payload.get("changes"), correction=True))
        if state["phase"] != "adventure" and state["fictional_time_seconds"] != 0:
            fail(423, "adventure_not_authorized", "Corrections cannot start an adventure")
    elif kind == "pause":
        state["paused"] = True
    elif kind == "resume":
        if state["phase"] != "adventure":
            fail(423, "adventure_not_authorized", "Use the separate start adventure confirmation")
        if state["level_up_freeze"]:
            fail(423, "advancement_frozen", "Advancement must be resolved before a separate resume")
        state["paused"] = False
    else:
        fail(422, "chat_gm_adjudicates", "Use saved random tools and save_chat_update for chat-led mechanics")
    return {"kind": kind, "reason": payload.get("reason")}


def snapshot(db, state):
    records.insert(db, "chat_versions_v1", {"campaign_id": state["id"], "version": state["version"],
                                           "data": canonical(state)})


class ChatGame:
    def __init__(self, engine):
        self.engine, self.store = engine, engine.store

    def create(self, owner, name, action_id, disposable=False, game_id="age-of-convergence", *, sovereign_ruleset=None):
        if game_id == "dnd-2024":
            from .dnd5e import DndGame
            return DndGame(self.engine).create(owner, name, action_id, disposable)
        from .game_profiles import validate_game, SOVEREIGN, VERSION
        try:
            validate_game(game_id)
        except ValueError as error:
            fail(422, "invalid_game", str(error))
        identifier(action_id, "action_id")
        text(name, "name", 80)
        if not name.strip() or type(disposable) is not bool:
            fail(422, "invalid_chat_update", "A game needs a name and boolean disposable flag")
        from .sovereign_play import PROFILE as embodied_profile
        if sovereign_ruleset is not None and (game_id != SOVEREIGN or sovereign_ruleset != embodied_profile):
            fail(422, "invalid_game", "Only the existing embodied profile may be selected explicitly")
        laws = game_id == SOVEREIGN and sovereign_ruleset is None
        request_fields = {"mode": "chat", "name": name, "disposable": disposable}
        if game_id != "age-of-convergence":
            request_fields["game_id"] = game_id
        if sovereign_ruleset:
            request_fields["sovereign_ruleset"] = sovereign_ruleset
        request = canonical(request_fields)
        with self.store.transaction() as db:
            prior = records.get(db, "creations_v1", {"owner": owner, "action_id": action_id})
            if prior:
                if prior["request"] != request:
                    fail(409, "idempotency_conflict", "action_id already has different arguments")
                result = json.loads(prior["result"])
                if result.get("_campaign_deleted"):
                    fail(410, "campaign_deleted", "The campaign created by this action was deleted")
                return result
            attributes = dict.fromkeys(ATTRIBUTES, 5)
            stats = derived(attributes)
            stats.pop("sta_max")
            stats.update(starting_resources(attributes))
            character = {"name": name.strip(), "class_name": "Unassigned", "rarity": "COMMON",
                         "attributes": attributes, **stats, "level": 1, "xp": 0, "xp_total": 0,
                         "xp_next": 100, "scene_counter": 0, "attribute_points": 0,
                         "skill_points": 0, "talent_points": 0, "title": None, "background": None,
                         **{key: stats[key + "_max"] for key in ("hp", "mp")}}
            state = {"id": "chat-" + uuid.uuid4().hex, "name": name.strip(), "version": 1,
                     "mode": "chat", "rules_version": RULES_VERSION, "rules_profile": PROFILE,
                     "game_id": game_id, "game_rules_version": VERSION,
                     "phase": "character_draft",
                     "paused": True, "disposable": disposable, "character": character,
                     "level_up_freeze": False, "equipment": dict.fromkeys(EQUIPMENT_SLOTS),
                     **{key: [] for key in COLLECTIONS}, "world": {}, "creation": {}, "funds": {},
                     "current_location": "Character creation", "opening_preview": "", "notes": "",
                     "fictional_time_seconds": 0, "advancement": {}, "rarity_candidates": {}, "last_event": None}
            from .campaign_focus import DEFAULTS
            state["campaign_preferences"] = dict(DEFAULTS)
            if laws:
                from .sovereign_laws import initial, SELECTIONS, SAVED_BOARD_SETUP
                state["rules_profile"] = SOVEREIGN_LAWS
                state["character"] = {key: character[key] for key in ("name", "class_name", "rarity")}
                state["character"]["attributes"] = {"LCK": 9}
                state["character"]["level"] = 1
                state["sovereignty"] = initial()
                state["creation"]["selection_policy"] = dict(SELECTIONS)
                state["creation"]["setup_version"] = SAVED_BOARD_SETUP
            elif game_id == SOVEREIGN:
                from .sovereign_play import GROWTH
                state["creation"]["sovereign_ruleset"] = embodied_profile
                from .sovereignty import initial
                state["sovereignty"] = initial(GROWTH["sovereign_start"])
                from .personal_powers import initial as personal_initial
                state["personal_powers"] = personal_initial()
            records.insert(db, "campaigns_v1", {"id": state["id"], "owner": owner, "version": 1, "data": canonical(state)})
            self.engine._append(db, state, {"kind": "create_chat_game", "action_id": action_id})
            records.update(db, "campaigns_v1", {"id": state["id"]}, {"data": canonical(state)})
            snapshot(db, state)
            result = public_state(state)
            records.insert(db, "creations_v1", {"owner": owner, "action_id": action_id,
                                               "campaign_id": state["id"],
                                               "request": request, "result": canonical(result)})
            return result

    def update(self, owner, campaign_id, action_id, expected_version, summary, changes, begin_adventure=False):
        identifier(action_id, "action_id")
        number(expected_version, "expected_version", 1)
        text(summary, "summary", 2000)
        if not summary.strip():
            fail(422, "invalid_chat_update", "A save needs a summary")
        if type(begin_adventure) is not bool:
            fail(422, "invalid_chat_update", "begin_adventure must be boolean")
        # Older connected tool schemas only expose the existing changes object.
        if type(changes) is dict and "begin_adventure" in changes:
            changes = copy.deepcopy(changes)
            nested_start = changes.pop("begin_adventure")
            if type(nested_start) is not bool or begin_adventure and not nested_start:
                fail(422, "invalid_chat_update", "Use a consistent boolean begin_adventure")
            begin_adventure = begin_adventure or nested_start
        # Both rule profiles share JSON bounds before hashing an idempotent request.
        if type(changes) is not dict:
            fail(422, "invalid_chat_update", "changes must be an object")
        bounded_json(changes)
        request = canonical({"expected_version": expected_version, "summary": summary, "changes": changes})
        if begin_adventure:
            request = canonical({"expected_version": expected_version, "summary": summary,
                                 "changes": changes, "begin_adventure": True})
        with self.store.transaction() as db:
            state = self.engine._get(db, owner, campaign_id)
            if state.get("game_id") == "dnd-2024":
                from .dnd5e import DndGame
                return DndGame(self.engine).update(owner, campaign_id, action_id, expected_version,
                    summary, changes, begin_adventure, _db=db, _state=state)
            validate_changes(changes, allow_empty=begin_adventure)
            if state.get("mode") != "chat":
                fail(422, "chat_mode_required", "Existing campaigns cannot be converted or changed by this tool")
            prior = records.get(db, "chat_updates_v1", {"campaign_id": campaign_id, "action_id": action_id})
            if prior:
                if prior["request"] != request:
                    fail(409, "idempotency_conflict", "action_id already has different arguments")
                return json.loads(prior["result"])
            if state["version"] != expected_version:
                fail(409, "version_conflict", f"Current version is {state['version']}; read before saving again")
            if begin_adventure and state["phase"] not in {"character_draft", "ready"}:
                fail(409, "wrong_phase", "Creation is already complete")
            event_action = changes.get("event_transition", {}).get("roll_action_id") if type(changes.get("event_transition")) is dict else None
            event_row = records.get(db, "game_rolls_v1", {"owner": owner, "action_id": event_action}) if event_action else None
            if event_row and event_row.get("campaign_id") != campaign_id:
                fail(422, "event_receipt_required", "Event receipt belongs to another campaign")
            state = apply_changes(state, changes, completing=begin_adventure,
                                  event_receipt=json.loads(event_row["result"]) if event_row else None,
                                  dice=self.engine.dice)
            if begin_adventure:
                receipt = None if uses_sovereign_laws(state) else records.get(db, "game_rolls_v1", {"owner": owner,
                                                                                     "action_id": "starting-outfit-" + campaign_id})
                complete_creation(state, json.loads(receipt["result"]) if receipt else None)
            state["version"] += 1
            event = self.engine._append(db, state, {"kind": "chat_update", "action_id": action_id, "summary": summary})
            records.update(db, "campaigns_v1", {"id": campaign_id, "owner": owner},
                           {"version": state["version"], "data": canonical(state)})
            snapshot(db, state)
            result = {"campaign": public_state(state), "event": safe_event(event)}
            records.insert(db, "chat_updates_v1", {"campaign_id": campaign_id, "action_id": action_id,
                                                  "request": request, "result": canonical(result)})
            return result

    def version(self, owner, campaign_id, version):
        number(version, "version", 1)
        with self.store.transaction() as db:
            state = self.engine._get(db, owner, campaign_id)
            if state.get("mode") != "chat":
                fail(422, "chat_mode_required", "History is only available for chat-led games")
            row = records.get(db, "chat_versions_v1", {"campaign_id": campaign_id, "version": version})
            if row is None:
                fail(404, "not_found", "Saved version not found")
            return {"campaign": public_state(json.loads(row["data"])), "current_version": state["version"], "historical": True}
