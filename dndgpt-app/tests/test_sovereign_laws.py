import copy

import pytest

from app.campaign_archive import CampaignArchive
from app.chat_game import ChatGame
from app.engine import EngineError
from app.game_profiles import SOVEREIGN, SOVEREIGN_LAWS, rule_source
from app.game_random import GameRandom
from app.rules import Dice
from app.sovereign_laws import SAVED_BOARD_SETUP
from .test_server import tool


def offer(identity, name, rarity="RARE", **fields):
    return {"id": identity, "name": name, "rarity": rarity,
            "summary": "Opens a different approach.", "play_example": "Carry a guest through a reflection.", **fields}


def opening_boards(changes, mode):
    creation = changes["creation"]
    character = changes["character"]
    chosen_class = offer("keeper", character["class_name"], character["rarity"], embodiment=mode,
                         form="Inn reflection", domain="The mirrored inn", drive="Shelter stranded guests")
    cast = (
        ("Storm whale", "mobile", "Tie drowned ships to the surface", "Pull a wreck up inside its storm wake."),
        ("Living aqueduct", "bound", "Keep the upper streets from collapsing", "Divert a flood through its own stone ribs."),
        ("Many-bodied flock", "distributed", "Gather voices erased from public songs", "Hear a lost verse by surrounding its singer."),
        ("Road made of bells", "bound", "Bring travelers back to a forgotten market", "Sound a bell to make a dead-end road lead home."),
        ("Burrowing star", "mobile", "Find a resting place beneath the cold coast", "Dig through wet clay by hardening a tunnel with light."),
        ("Moonlit marsh", "bound", "Keep migratory creatures safe through winter", "Raise a quiet reed bed from drowned farmland."),
        ("Scattered masks", "distributed", "Collect unfinished roles from abandoned theaters", "Take turns speaking with a missing actor's voice."),
        ("Glass tide", "mobile", "Reclaim pieces lost when the shore changed", "Lift an object in a wave that remembers its shape."),
        ("Walking ruin", "mobile", "Carry displaced towns into new territory", "March with a village sheltered inside the collapsed tower."),
        ("Rain library", "bound", "Preserve accounts of places no longer on the map", "Read a town's last day from rain caught in a gutter."),
        ("Shared dream", "distributed", "Find the child whose dream connects its sleepers", "Leave the same clue in three sleeping minds."),
    )
    others = [offer("other-" + str(n), name, embodiment=body, form=name,
                    domain="Territory of " + name, drive=drive, play_example=example)
              for n, (name, body, drive, example) in enumerate(cast)]
    boards = [{"id": "opening-class", "kind": "class", "offers": [chosen_class, *others],
               "selected_ids": ["keeper"], "complete": True}]
    for key, kind, picks in (
        ("core", "personal", changes["upsert"]["abilities"][0]["upgrades"]),
        ("sovereign", "sovereign", changes["sovereignty"]["domain"]["upgrades"]),
        ("origin", "origin", creation.get("origins") or [creation["origin"]]),
        ("title", "title", creation.get("titles") or [creation["title"]]),
    ):
        offers = [offer(row["id"], row["name"], row["rarity"]) for row in picks]
        offers.extend(offer(key + "-option-" + str(n), key + " option " + str(n)) for n in range(6 - len(picks)))
        boards.append({"id": "opening-" + key, "kind": kind, "offers": offers,
                       "selected_ids": [row["id"] for row in picks], "complete": True})
    return boards


def build(mode="bound", paired=False, rarity="RARE"):
    changes = {
        "character": {"name": "The Still Guest", "class_name": "Keeper of reflections", "rarity": rarity,
                      "story_summary": "A guest woke in the village's empty mirrors."},
        "creation": {
            # Retain the previously published single-identity fixture for compatibility checks.
            "selection_policy": {"class_offers": 12, "other_offers": 6, "picks": 1},
            "sovereign_body": {"mode": mode, "form": "A reflected silhouette",
                "description": "A visible figure in linked reflective surfaces.",
                "reach": "Acts through reflections that bear its handprint.",
                "perception": "Sees out through the glass that holds it.",
                "core_location": "The silver window above the inn"},
            "origin": {"id": "arrival", "name": "An unclaimed invitation", "rarity": "UNCOMMON",
                "history": "Woke when an invitation was held up to the empty window.",
                "effect": "Can leave its reflection on a written invitation.", "upgrades": []},
            "title": {"id": "opener", "name": "The Door Opener", "rarity": "RARE",
                "deed": "Opened the flood-bound inn's mirrored door for its guests.",
                "recognition": "The inn's rescued guests know the name.",
                "effect": "Can open a door by touching its reflected handle.", "upgrades": []}},
        "upsert": {"abilities": [
            {"id": key, "name": name, "rarity": rarity, "mechanics_display": effect,
             "simple": effect, "flavor_text": "A guest answers from the glass.",
             "appearance": "Silver handprints gather at the mirror's edge as the guest " + name.lower() + ".", "upgrades": []}
            for key, name, effect in (
                ("step", "Borrow a doorway", "Move between reflections that bear your handprint."),
                ("carry", "The other side", "Carry a real object inside its reflection."),
                ("listen", "Last guest", "Hear the last spoken words a mirror reflected."),
                ("turn", "A second face", "Turn an object's reflected face toward someone watching."))]},
        "sovereignty": {"domain": {"name": "The mirrored inn", "description": "An inn linked by marked glass.",
            "capabilities": [{"id": "door", "name": "The shared doorway", "effect": "Guests can cross the marked threshold."}]},
            "formations": [{"id": "moths", "name": "Glass moths", "description": "A drifting cloud of mirrored wings.",
                            "abilities": [{"id": "signal", "name": "Borrowed light", "effect": "Signal by turning reflected light."}],
                            "condition": "Whole", "orders": "Watch the creek"}]},
        "opening_preview": "A guest runs toward the creek as its bridge gives way.",
        "current_location": "The inn window",
        "world": {"summary": "After the Convergence, a reflected estuary joined the coast beside the old city. People now cross between the real port and its mirrored shore.",
                  "earth_connection": "A foreign inlet merged with the coast near Liverpool; the inn stands beside the joined shoreline."},
    }
    if paired:
        creation = changes["creation"]
        creation["selection_policy"]["picks"] = 2
        creation["origins"] = [creation.pop("origin"), {"id": "silver", "name": "Silver remembers", "rarity": "RARE",
            "history": "The invitation woke a guest in glass silvered from a lost kiln.",
            "effect": "Can retain a reflected flame to warm someone later.", "upgrades": []}]
        creation["titles"] = [creation.pop("title"), {"id": "shelter", "name": "Keeper of the Last Light", "rarity": "UNCOMMON",
            "deed": "Kept a reflected lamp lit while the inn flooded.", "recognition": "The rescued guests remember the light.",
            "effect": "Can shelter a small flame inside an unbroken reflection.", "upgrades": []}]
    for n in range(changes["creation"]["selection_policy"]["picks"]):
        changes["upsert"]["abilities"][0]["upgrades"].append({"id": "opening-core-" + str(n), "name": "An invited passage " + str(n),
            "rarity": "RARE", "effect": "Carry an invited guest." if n == 0 else "Leave a return reflection.", "source": "Creation"})
    changes["upsert"]["abilities"][0]["mechanics_display"] += " Carry invited guests and leave a return reflection."
    changes["sovereignty"]["domain"]["effect"] = "Guests can use safe reflected shelters and leave messages in connected glass."
    changes["sovereignty"]["domain"]["upgrades"] = [{"id": "opening-domain-" + str(n), "name": "The inn remembers " + str(n),
        "rarity": "RARE", "effect": "House a guest safely in connected glass." if n == 0 else "Leave a message for a later guest.", "source": "Creation"}
        for n in range(changes["creation"]["selection_policy"]["picks"])]
    changes["creation"]["selection_boards"] = opening_boards(changes, mode)
    return changes


def active(engine, mode="bound"):
    game = ChatGame(engine)
    draft = game.create("owner-a", "Laws fixture", "laws-create", True, SOVEREIGN)
    state = game.update("owner-a", draft["id"], "laws-opening", draft["version"], "Accept the creature", build(mode), True)["campaign"]
    return game, state


@pytest.mark.parametrize("mode", ["bound", "mobile", "distributed"])
def test_creature_with_origin_title_and_unusual_force_starts_without_old_stat_block(engine, mode):
    game, state = active(engine, mode)
    assert state["rules_profile"] == SOVEREIGN_LAWS
    assert state["phase"] == "adventure" and not state["paused"]
    assert state["creation"]["origin"]["effect"] and state["creation"]["title"]["effect"]
    assert len(state["abilities"]) == 4 and state["rules_check"]["ready"]
    assert not {"hp", "mp", "def"}.intersection(state["character"])
    assert state["character"]["level"] == 1 and state["character"]["attributes"]["LCK"] == 9
    assert not {"level", "limits", "next_milestone"}.intersection(state["sovereignty"]["domain"])
    assert not any(state["equipment"].values())
    assert game.create("owner-a", "Laws fixture", "laws-create", True, SOVEREIGN)["version"] == 1


@pytest.mark.parametrize("edge,draws,expected,outcome", [
    ("even", [0], 1, "threat"), ("even", [2], 3, "cost"), ("even", [5], 6, "clean"),
    ("player", [0, 5], 6, "clean"), ("opposition", [0, 5], 1, "threat")])
def test_real_maneuver_receipt_keeps_one_die_and_retry_never_rerolls(engine, edge, draws, expected, outcome):
    _, state = active(engine)
    values, consumed = iter(draws), []
    def draw(sides):
        consumed.append(sides)
        return next(values)
    random = GameRandom(engine.store, Dice(draw), engine)
    request = [{"kind": "maneuver", "label": "Catch the guest through the bridge reflection", "edge": edge}]
    result = random.roll("owner-a", "laws-maneuver", request, state["id"])
    kept = result["results"][0]["result"]
    assert kept["kept"] == expected and kept["outcome"] == outcome
    assert random.roll("owner-a", "laws-maneuver", request, state["id"]) == result
    assert consumed == [6] * len(draws)
    assert engine.get_campaign("owner-a", state["id"])["version"] == state["version"]
    with pytest.raises(EngineError, match="different roll arguments"):
        random.roll("owner-a", "laws-maneuver", [{**request[0], "edge": "opposition" if edge != "opposition" else "even"}], state["id"])


@pytest.mark.parametrize("scope", ["origin", "title"])
def test_identity_quest_awards_development_once_and_restores_with_its_history(engine, scope):
    game, state = active(engine)
    quest = {"id": "invitation", "quest_schema": 1, "name": "Find the invitation's sender",
        "finish_condition": "Read the sender's true signature.",
        "objectives": [{"id": "read", "text": "Read the original signature", "status": "pending"}],
        "system_reward": {"development": {"scope": scope, "summary": "Carry an invited guest through a reflected door."}}}
    state = game.update("owner-a", state["id"], "laws-quest-open", state["version"], "Take up the trail",
                        {"upsert": {"quest_log": [quest]}})["campaign"]
    origin = copy.deepcopy(state["creation"][scope])
    origin["effect"] += " Can bring an invited guest through a reflected doorway."
    origin["upgrades"] = [{"id": "guest", "name": "An invitation for two", "rarity": "RARE",
                           "effect": "Bring an invited guest through a reflected doorway.", "play_example": "Carry the flood warden through the inn window.", "source": "quest:invitation"}]
    with pytest.raises(EngineError, match="completed quest"):
        game.update("owner-a", state["id"], "laws-too-early", state["version"], "Attempt early reward",
                    {"creation": {scope: origin}})
    quest["objectives"][0]["status"] = "done"
    changes = {"upsert": {"quest_log": [quest]}, "creation": {scope: origin}, "fictional_time_seconds": 50}
    result = game.update("owner-a", state["id"], "laws-quest-close", state["version"], "The signature is found", changes)
    assert game.update("owner-a", state["id"], "laws-quest-close", state["version"], "The signature is found", changes) == result
    saved = result["campaign"]
    assert saved["quest_log"][0]["status"] == "completed"
    assert saved["creation"][scope] == origin
    duplicate = copy.deepcopy(origin)
    duplicate["upgrades"] = [{**origin["upgrades"][0], "id": "twice"}]
    duplicate["upgrades"].insert(0, origin["upgrades"][0])
    with pytest.raises(EngineError, match="once"):
        game.update("owner-a", saved["id"], "laws-duplicate", saved["version"], "Try duplicate reward", {"creation": {scope: duplicate}})
    archive = CampaignArchive(engine)
    restored = archive.restore("owner-a", archive.export("owner-a", saved["id"])["archive"], "laws-restore", True)["campaign"]
    assert restored["creation"][scope] == origin and restored["sovereignty"] == saved["sovereignty"]
    assert restored["paused"] and restored["id"] != saved["id"]
    assert engine.get_campaign("owner-a", saved["id"])["version"] == saved["version"]


def test_authenticated_rules_and_start_follow_new_profile_and_other_modes_remain_scoped(web):
    draft = tool(web, "create_chat_game", {"name": "Laws transport", "action_id": "laws-tool-create", "game_id": SOVEREIGN})["structuredContent"]["campaign"]
    checklist = tool(web, "read_rules", {"campaign_id": draft["id"], "document": "hardener"})["structuredContent"]
    assert checklist["index_request"]["campaign_id"] == draft["id"]
    book = tool(web, "read_rules", checklist["index_request"])["structuredContent"]
    assert "identity | Origin and Title" in book["content"]
    assert "maneuvers | One real roll" in book["content"]
    started = tool(web, "save_chat_update", {"campaign_id": draft["id"], "action_id": "laws-tool-start",
        "expected_version": 1, "summary": "Accept the creature", "changes": {**build(paired=True), "begin_adventure": True}})
    assert not started.get("isError"), started
    assert started["structuredContent"]["campaign"]["phase"] == "adventure"
    assert len(started["structuredContent"]["campaign"]["creation"]["origins"]) == 2
    assert len(started["structuredContent"]["campaign"]["creation"]["titles"]) == 2
    from app.sovereign_play import PROFILE
    old = tool(web, "create_chat_game", {"name": "Archived profile", "action_id": "laws-old-profile", "game_id": SOVEREIGN,
                                         "sovereign_ruleset": PROFILE})["structuredContent"]["campaign"]
    old_book = tool(web, "read_rules", {"campaign_id": old["id"], "document": "index"})["structuredContent"]
    assert "sovereign-creation" in old_book["content"] and old_book["source_sha256"] != book["source_sha256"]
    # An uncertain pre-release creation can be retried after the default profile changes.
    # Preserve its original request shape and return guidance for the recovered save.
    import json
    from app import records
    from app.storage import canonical
    with web.app.state.engine.store.transaction() as db:
        receipt = records.get(db, "creations_v1", {"action_id": "laws-old-profile"})
        request = json.loads(receipt["request"])
        request.pop("sovereign_ruleset")
        records.update(db, "creations_v1", {"owner": receipt["owner"], "action_id": "laws-old-profile"},
                       {"request": canonical(request)})
    replay = tool(web, "create_chat_game", {"name": "Archived profile", "action_id": "laws-old-profile", "game_id": SOVEREIGN})["structuredContent"]
    assert replay["campaign"]["id"] == old["id"] and replay["standard_play"]["resources"] == ["HP", "MP"]
    assert rule_source("age-of-convergence")["source_sha256"] == "94ec7b0882418a00fc6140c09fa725984be02aaa3d70f9cf7664fcb55399a529"


def test_incomplete_identity_and_paused_maneuver_leave_saved_state_intact(engine):
    game = ChatGame(engine)
    draft = game.create("owner-a", "Draft", "laws-incomplete", True, SOVEREIGN)
    changes = build()
    changes["creation"].pop("origin")
    with pytest.raises(EngineError, match="Origin"):
        game.update("owner-a", draft["id"], "laws-incomplete-start", 1, "Incomplete build", changes, True)
    assert engine.get_campaign("owner-a", draft["id"])["version"] == 1
    random = GameRandom(engine.store, Dice(lambda _: pytest.fail("Rolled during creation")), engine)
    with pytest.raises(EngineError, match="active adventure"):
        random.roll("owner-a", "laws-blocked-roll", [{"kind": "maneuver", "label": "Unstarted", "edge": "even"}], draft["id"])


def test_maneuver_and_independent_surprise_share_one_receipt_and_saved_outcome(engine):
    from .test_world_events import pool
    game, state = active(engine)
    draws = iter([4, 99])  # Clean d6 maneuver; contextual d100 surprise does not trigger.
    random = GameRandom(engine.store, Dice(lambda _: next(draws)), engine)
    action = "event-" + state["id"] + "-creek"
    request = [{"kind": "maneuver", "label": "Bring the guest across", "edge": "even"},
               {"kind": "world_event", "label": "The creek route", "context": "frontier",
                "transition_id": "creek", "pool": pool()}]
    rolled = random.roll("owner-a", action, request, state["id"])
    assert rolled["results"][0]["result"]["outcome"] == "clean"
    changes = {"fictional_time_seconds": 60, "current_location": "The far-bank window",
        "event_transition": {"id": "creek", "context": "frontier", "eligible": True, "roll_action_id": action},
        "continuity": {"last_action": "Brought the guest across through the bridge reflection.",
                       "outcome": "The guest reaches the far bank.", "pending_decision": "Follow the guest or return?"}}
    result = game.update("owner-a", state["id"], "laws-crossing", state["version"], "The guest reaches safety", changes)
    assert result["campaign"]["version"] == state["version"] + 1
    assert result["campaign"]["event_tracking"]["last_check"]["outcome"] == "no_event"
    assert game.update("owner-a", state["id"], "laws-crossing", state["version"], "The guest reaches safety", changes) == result
    assert random.roll("owner-a", action, request, state["id"]) == rolled


def test_twelve_independent_class_rolls_and_complete_board_contract(engine):
    game = ChatGame(engine)
    draft = game.create("owner-a", "Twelve classes", "twelve-create", True, SOVEREIGN)
    assert draft["creation"]["selection_policy"] == {"class_offers": 12, "other_offers": 6, "picks": 2}
    draft = game.update("owner-a", draft["id"], "twelve-world", draft["version"], "Introduce the Convergence coast", {"world": build()["world"]})["campaign"]
    draws, used = iter([value for natural in [0, 2000, 5000, 7500, 9000, 9700] * 2 for value in (natural, 9999)]), []
    def draw(sides):
        used.append(sides)
        return next(draws)
    random = GameRandom(engine.store, Dice(draw), engine)
    requests = [{"label": "Class concept " + str(n), "kind": "rarity"} for n in range(12)]
    receipt = random.roll("owner-a", "twelve-class-rarities", requests, draft["id"])
    assert used == [10000] * 24
    assert [row["result"]["final_rarity"] for row in receipt["results"]] == ["COMMON", "UNCOMMON", "RARE", "EPIC", "LEGENDARY", "UNIQUE"] * 2
    assert random.roll("owner-a", "twelve-class-rarities", requests, draft["id"]) == receipt
    board = copy.deepcopy(build()["creation"]["selection_boards"][0])
    board.update(selected_ids=[], complete=False)
    for item, roll in zip(board["offers"], receipt["results"]):
        item["rarity"] = roll["result"]["final_rarity"]
    with pytest.raises(EngineError, match="complete board"):
        game.update("owner-a", draft["id"], "three-classes", draft["version"], "Attempt a reduced board",
                    {"creation": {"selection_boards": [{**board, "offers": board["offers"][:3]}]}})
    saved = game.update("owner-a", draft["id"], "twelve-classes", draft["version"], "Offer twelve classes",
                        {"creation": {"selection_boards": [board]}})["campaign"]
    assert len(saved["creation"]["selection_boards"][0]["offers"]) == 12
    assert saved["fictional_time_seconds"] == 0 and len(used) == 24


def test_two_identity_picks_and_six_option_upgrade_boards_start_without_losing_four_laws(engine):
    game = ChatGame(engine)
    draft = game.create("owner-a", "Paired identity", "pairs-create", True, SOVEREIGN)
    changes = build(paired=True)
    board = next(board for board in changes["creation"]["selection_boards"] if board["id"] == "opening-core")
    second = board["selected_ids"].pop()
    with pytest.raises(EngineError, match="selected picks"):
        game.update("owner-a", draft["id"], "pairs-one-pick", 1, "Attempt one of two picks", changes, True)
    board["selected_ids"].append(second)
    result = game.update("owner-a", draft["id"], "pairs-start", 1, "Choose both identity traits and Titles", changes, True)
    assert game.update("owner-a", draft["id"], "pairs-start", 1, "Choose both identity traits and Titles", changes, True) == result
    state = result["campaign"]
    assert state["phase"] == "adventure" and state["rules_check"]["ready"]
    assert len(state["abilities"]) == 4
    assert len(state["abilities"][0]["upgrades"]) == 2
    assert len(state["creation"]["origins"]) == len(state["creation"]["titles"]) == 2
    assert all(owner["effect"] for scope in ("origins", "titles") for owner in state["creation"][scope])
    archive = CampaignArchive(engine)
    restored = archive.restore("owner-a", archive.export("owner-a", state["id"])["archive"], "pairs-restore", True)["campaign"]
    assert restored["creation"] == state["creation"]


def test_future_offer_preferences_preserve_issued_boards_and_paused_creature(engine):
    game = ChatGame(engine)
    draft = game.create("owner-a", "Offer preferences", "offer-prefs-create", True, SOVEREIGN)
    changes = build(paired=True)
    state = game.update("owner-a", draft["id"], "offer-prefs-start", 1, "Choose the creature", changes, True)["campaign"]
    from .conftest import commit
    state = commit(engine, state, "pause")["campaign"]
    saved = game.update("owner-a", state["id"], "offer-prefs-change", state["version"], "Change future offer counts",
        {"creation": {"selection_policy": {"class_offers": 12, "other_offers": 8, "picks": 3}}})["campaign"]
    assert saved["paused"] and saved["fictional_time_seconds"] == state["fictional_time_seconds"]
    assert saved["character"] == state["character"] and saved["abilities"] == state["abilities"]
    assert saved["creation"]["selection_boards"] == state["creation"]["selection_boards"]
    assert saved["rules_check"]["ready"]


def test_missing_opening_board_blocks_start_and_saved_choices_survive_partial_updates(engine):
    game = ChatGame(engine)
    draft = game.create("owner-a", "Recoverable choices", "board-recovery-create", True, SOVEREIGN)
    changes = build(paired=True)
    boards = changes["creation"].pop("selection_boards")
    for upgrade in (*changes["upsert"]["abilities"][0]["upgrades"], *changes["sovereignty"]["domain"]["upgrades"]):
        upgrade["play_example"] = "Use the new capability to guide someone through the inn's marked glass."
    with pytest.raises(EngineError, match="sovereign choices"):
        game.update("owner-a", draft["id"], "missing-all-boards", 1, "Skip the choices", changes, True)
    class_board = {**boards[0], "selected_ids": [], "complete": False}
    issued = game.update("owner-a", draft["id"], "save-class-board", 1, "Offer classes",
                         {"world": changes["world"], "creation": {"selection_boards": [class_board]}})["campaign"]
    changed = copy.deepcopy(class_board)
    changed["offers"][0]["rarity"] = "UNIQUE"
    with pytest.raises(EngineError, match="original rarity rolls"):
        game.update("owner-a", draft["id"], "reroll-hidden", issued["version"], "Rewrite an offer",
                    {"creation": {"selection_boards": [changed]}})
    changes["creation"]["selection_boards"] = [
        {"id": "opening-class", "selected_ids": ["keeper"], "complete": True}, *boards[1:]]
    started = game.update("owner-a", draft["id"], "apply-saved-boards", issued["version"],
                          "Choose the creature", changes, True)["campaign"]
    assert started["creation"]["selection_boards"][0]["offers"] == issued["creation"]["selection_boards"][0]["offers"]
    assert len(started["sovereign_world_cast"]) == 11
    assert all(not actor["introduced"] for actor in started["sovereign_world_cast"])
    assert "sovereign:keeper" not in {actor["id"] for actor in started["sovereign_world_cast"]}


def test_bound_domain_playtest_rival_changes_scene_and_new_domain_move_changes_next_choice(engine):
    game, state = start_pair(engine)
    identity = state["id"]
    assert state["creation"]["sovereign_body"]["mode"] == "bound"
    rival = next(actor for actor in state["sovereign_world_cast"] if actor["form"] == "Living aqueduct")
    assert not rival["introduced"]

    def save(label, changes):
        nonlocal state
        state = game.update("owner-a", identity, label, state["version"], label, changes)["campaign"]

    quest = level_quest("save-the-guests")
    quest.update(name="Shelter the stranded ferry crew", finish_condition="The ferry crew reaches living shelter.")
    quest["objectives"][0]["text"] = "Guide the crew into the mirrored inn"
    save("announce-milestone", {"upsert": {"quest_log": [quest]}})
    # The body stays fixed. The player acts through a marked reflection while another Sovereign acts independently.
    dice = GameRandom(engine.store, Dice(lambda _: 0), engine)
    draw = dice.roll("owner-a", "hold-floodgate", [
        {"kind": "maneuver", "label": "Brace the inn sluice from its reflection", "edge": "even"}], identity)
    assert draw["results"][0]["result"]["kept"] == 1
    save("first-brace-fails", {
        "continuity": {"outcome": "The sluice gives under the backflow.",
                       "obstacles": {"sluice": {"name": "The inn sluice", "attempts": 1, "status": "open"}},
                       "developments": [{"title": "The upper streets drain",
                                         "situation": "Water is arriving from the Living Aqueduct's Domain."}]},
        "life_updates": {"actors": [{"id": rival["id"], "name": rival["name"], "kind": "rival",
                                    "description": "A living stone waterway above the town.",
                                    "goal": "Drain the upper streets before they collapse."}]},
    })
    assert next(actor for actor in state["sovereign_world_cast"] if actor["id"] == rival["id"])["introduced"]
    assert engine.get_campaign("owner-a", identity)["continuity"]["obstacles"]["sluice"]["attempts"] == 1
    with pytest.raises(EngineError, match="second attempt"):
        save("same-lock-new-menu", {"continuity": {
            "obstacles": {"sluice": {"name": "The flood gate", "attempts": 2, "status": "open"}}}})
    save("redirect-to-reflections", {"continuity": {
        "obstacles": {"sluice": {"name": "The flood gate", "attempts": 2, "status": "redirected"}},
        "outcome": "The sluice route closes. The ferry draws alongside a marked reflection.",
        "pending_decision": "Lead the crew through the reflected doorway or stay to warn the Aqueduct.",
    }})
    with pytest.raises(EngineError, match="attempt count and outcome"):
        save("retry-the-closed-route", {"continuity": {
            "obstacles": {"sluice": {"name": "Another name for the gate", "attempts": 1, "status": "open"}}}})

    quest = copy.deepcopy(state["quest_log"][0])
    quest["objectives"][0]["status"] = "done"
    save("shelter-the-crew", {"upsert": {"quest_log": [quest]}})
    assert state["character"]["level"] == 2
    assert state["quest_settlements"]["save-the-guests"]["system"]["sovereign_picks"] == 2
    domain = copy.deepcopy(state["sovereignty"]["domain"])
    new_moves = [
        {"id": "loan-mirrors", "name": "Windows on Loan", "rarity": "RARE",
         "effect": "An invited crew can temporarily link its intact shipboard glass to the inn.",
         "play_example": "Send the Glass Moths through a ferry window beyond your anchored shoreline."},
        {"id": "open-dry-dock", "name": "A Room for the Tide", "rarity": "RARE",
         "effect": "The inn can turn a connected room into a dry dock for a small vessel.",
         "play_example": "House the ferry inside the mirrored pantry until its hull can be repaired."},
    ]
    options = [{**move, "summary": move["effect"]} for move in new_moves]
    options.extend(offer("level-option-" + str(n), "Alternate development " + str(n)) for n in range(4))
    board = {"id": "ferry-developments", "kind": "sovereign", "offers": options, "selected_ids": [], "complete": False}
    save("issue-earned-development-choices", {"creation": {"selection_boards": [board]}})
    for move in new_moves:
        domain["upgrades"].append({**move, "source": "quest:save-the-guests"})
    save("unlock-two-domain-moves", {"sovereignty": {"domain": domain},
          "creation": {"selection_boards": [{"id": board["id"], "selected_ids": [move["id"] for move in new_moves],
                                             "complete": True}]}})
    save("use-the-loaned-window", {"continuity": {
        "outcome": "The flock reaches the drifting ferry through its borrowed window.",
        "pending_decision": "Reach the flooded quay or pull the ferry into the inn for repairs.",
        "scene_card": {"title": "The Ferry in the Window",
                       "paragraphs": ["With Windows on Loan, the Glass Moths cross into the drifting ferry's window."],
                       "glossary": [{"term": "Windows on Loan", "description": new_moves[0]["effect"], "rarity": "RARE"}],
                       "choices": [{"title": "Reach the flooded quay"}, {"title": "Shelter the ferry"}],
                       "results": ["The flock reached a vessel beyond the inn's anchored glass."]}}})
    saved = engine.get_campaign("owner-a", identity)
    assert saved["creation"]["sovereign_body"] == state["creation"]["sovereign_body"]
    assert saved["creation"]["sovereign_body"]["core_location"] == "The silver window above the inn"
    assert saved["sovereignty"]["domain"]["upgrades"][-2]["play_example"] == new_moves[0]["play_example"]
    assert saved["continuity"]["scene_card"]["choices"][1]["title"] == "Shelter the ferry"
    assert len(saved["creation"]["selection_boards"]) == 6


def test_advertised_two_pick_identity_reward_applies_both_once_and_preserves_parent_rarity(engine):
    game = ChatGame(engine)
    draft = game.create("owner-a", "Two rewards", "two-rewards-create", True, SOVEREIGN)
    state = game.update("owner-a", draft["id"], "two-rewards-start", 1, "Begin the creature", build(paired=True), True)["campaign"]
    quest = {"id": "lost-glass", "name": "Recover the lost glass", "quest_schema": 1,
             "finish_condition": "The original glass is recovered.",
             "objectives": [{"id": "recover", "text": "Recover the original glass", "status": "pending"}],
             "system_reward": {"development": {"scope": "origin", "summary": "Awaken two new uses of your origin traits.", "picks": 2}}}
    state = game.update("owner-a", state["id"], "two-rewards-offer", state["version"], "Take the quest", {"upsert": {"quest_log": [quest]}})["campaign"]
    origins = copy.deepcopy(state["creation"]["origins"])
    for n, origin in enumerate(origins):
        origin["effect"] += " The recovered glass enables a new use."
        origin["upgrades"] = [{"id": "awakening-" + str(n), "name": "New glass application " + str(n),
            "effect": "Carry a reflected guest." if n == 0 else "Keep a reflected warmth through rain.",
            "rarity": "EPIC", "play_example": "Bring warmth through the recovered glass to a stranded guest.", "source": "quest:lost-glass"}]
    quest["objectives"][0]["status"] = "done"
    changes = {"creation": {"origins": origins}, "upsert": {"quest_log": [quest]}}
    result = game.update("owner-a", state["id"], "two-rewards-close", state["version"], "The glass returns", changes)
    assert game.update("owner-a", state["id"], "two-rewards-close", state["version"], "The glass returns", changes) == result
    saved = result["campaign"]
    assert [row["rarity"] for row in saved["creation"]["origins"]] == [row["rarity"] for row in state["creation"]["origins"]]
    assert all(len(row["upgrades"]) == 1 for row in saved["creation"]["origins"])
    assert saved["character"]["rarity"] == state["character"]["rarity"]
    third = copy.deepcopy(origins)
    third[0]["upgrades"].append({**third[0]["upgrades"][0], "id": "third-award"})
    with pytest.raises(EngineError, match="promised development picks once"):
        game.update("owner-a", saved["id"], "two-rewards-third", saved["version"], "Attempt an extra reward", {"creation": {"origins": third}})


@pytest.mark.parametrize("missing", ["core", "sovereign", "world"])
def test_creation_cannot_omit_either_starting_reward_or_world_introduction(engine, missing):
    game = ChatGame(engine)
    state = game.create("owner-a", "Complete starting awards", "complete-awards-create", True, SOVEREIGN)
    changes = build(paired=True)
    if missing == "core":
        changes["upsert"]["abilities"][0]["upgrades"] = []
    elif missing == "sovereign":
        changes["sovereignty"]["domain"]["upgrades"] = []
    else:
        changes.pop("world")
    with pytest.raises(EngineError, match="starting|world introduction"):
        game.update("owner-a", state["id"], "incomplete-start", 1, "Attempt to skip a required part", changes, True)
    assert engine.get_campaign("owner-a", state["id"])["version"] == 1
    saved = game.update("owner-a", state["id"], "complete-start", 1, "Apply the complete chosen build", build(paired=True), True)["campaign"]
    assert saved["rules_check"]["ready"]
    assert len(saved["abilities"][0]["upgrades"]) == len(saved["sovereignty"]["domain"]["upgrades"]) == 2
    assert "vulnerability" not in saved["creation"]["sovereign_body"]


def test_new_class_generation_waits_for_world_and_uses_server_rarity_score(engine):
    game = ChatGame(engine)
    state = game.create("owner-a", "World comes first", "world-first-create", True, SOVEREIGN)
    used = []
    def draw(sides):
        used.append(sides)
        return 9999
    random = GameRandom(engine.store, Dice(draw), engine)
    request = [{"kind": "rarity", "label": "First class", "luck": 1}]
    with pytest.raises(EngineError, match="world introduction"):
        random.roll("owner-a", "world-first-roll", request, state["id"])
    assert not used
    state = game.update("owner-a", state["id"], "world-first-intro", 1, "Introduce the merged coast", {"world": build()["world"]})["campaign"]
    result = random.roll("owner-a", "world-first-roll", request, state["id"])
    audit = random.get("owner-a", "world-first-roll", True)["results"][0]["result"]
    assert audit["luck"] == 9 and audit["luck_threshold"] == 1000
    assert "luck" not in result["results"][0]["result"]
    assert used == [10000, 10000]
    assert engine.get_campaign("owner-a", state["id"])["version"] == state["version"]


def level_quest(key):
    return {"id": key, "quest_schema": 1, "name": "Restore the crossing " + key,
        "finish_condition": "The trapped guests reach the far bank.",
        "objectives": [{"id": "cross", "text": "Bring the trapped guests to safety", "status": "pending"}],
        "system_reward": {"level_up": True}}


def start_pair(engine):
    game = ChatGame(engine)
    state = game.create("owner-a", "Leveling creature", "leveling-create", True, SOVEREIGN)
    return game, game.update("owner-a", state["id"], "leveling-start", 1, "Choose the complete build", build(paired=True), True)["campaign"]


def test_numbered_levels_pay_regular_and_fourth_level_rewards_once(engine):
    game, state = start_pair(engine)
    original_class = state["character"]["class_name"]
    for level in (2, 3, 4):
        key = "level-" + str(level)
        quest = level_quest(key)
        state = game.update("owner-a", state["id"], key + "-offer", state["version"], "Announce the next milestone", {"upsert": {"quest_log": [quest]}})["campaign"]
        quest = copy.deepcopy(next(row for row in state["quest_log"] if row["id"] == key))
        assert quest["system_reward"]["level_up"] == {"core_picks": 2, "sovereign_picks": 2, "major_picks": 2}
        quest["objectives"][0]["status"] = "done"
        law, domain = copy.deepcopy(state["abilities"][0]), copy.deepcopy(state["sovereignty"]["domain"])
        for kind in (["core", "major"] if level == 4 else ["core"]):
            for n in range(2):
                law["upgrades"].append({"id": key + kind + str(n), "name": "New reflection " + key + kind + str(n),
                    "rarity": "RARE", "effect": "A new way to carry a real guest through connected glass.",
                    "play_example": "Carry a stranded guest past the ford through marked glass.", "source": "quest:" + key, "award_kind": kind})
        for n in range(2):
            domain["upgrades"].append({"id": key + "domain" + str(n), "name": "A new guest room " + key + str(n),
                "rarity": "RARE", "effect": "The inn can house an expedition in an established reflection.", "play_example": "Let the stranded expedition shelter inside the window.", "source": "quest:" + key})
        law["mechanics_display"] += " Carry another kind of guest through established glass."
        domain["effect"] += " House another kind of expedition."
        changes = {"upsert": {"quest_log": [quest], "abilities": [law]}, "sovereignty": {"domain": domain}}
        result = game.update("owner-a", state["id"], key + "-close", state["version"], "The guests reach safety", changes)
        assert game.update("owner-a", state["id"], key + "-close", state["version"], "The guests reach safety", changes) == result
        saved = result["campaign"]
        assert saved["character"]["level"] == level
        assert saved["character"]["attributes"]["LCK"] == 9 + level - 1
        assert saved["character"]["class_name"] == original_class and len(saved["abilities"]) == 4
        earned = saved["quest_settlements"][key]["system"]
        assert earned["core_picks"] == earned["sovereign_picks"] == 2
        assert earned["major_picks"] == (2 if level == 4 else 0)
        assert len(saved["abilities"][0]["upgrades"]) - len(state["abilities"][0]["upgrades"]) == (4 if level == 4 else 2)
        assert len(saved["sovereignty"]["domain"]["upgrades"]) - len(state["sovereignty"]["domain"]["upgrades"]) == 2
        extra = copy.deepcopy(law)
        extra["upgrades"].append({**law["upgrades"][-1], "id": key + "-extra"})
        with pytest.raises(EngineError, match="promised development picks once"):
            game.update("owner-a", saved["id"], key + "-extra", saved["version"], "Attempt one extra refinement", {"upsert": {"abilities": [extra]}})
        state = saved
    archive = CampaignArchive(engine)
    restored = archive.restore("owner-a", archive.export("owner-a", state["id"])["archive"], "leveling-restore", True)["campaign"]
    assert restored["character"] == state["character"] and restored["quest_settlements"] == state["quest_settlements"]


def test_ascension_promotes_all_four_laws_preserving_existing_upgrades(engine):
    game, state = start_pair(engine)
    quest = level_quest("ascend")
    quest["system_reward"] = {"class_ascension": True}
    state = game.update("owner-a", state["id"], "ascension-offer", state["version"], "Announce the ascension", {"upsert": {"quest_log": [quest]}})["campaign"]
    quest = copy.deepcopy(state["quest_log"][0]); quest["objectives"][0]["status"] = "done"
    law = copy.deepcopy(state["abilities"][0])
    old_children = copy.deepcopy(law["upgrades"])
    for n in range(2):
        law["upgrades"].append({"id": "ascend-" + str(n), "name": "A larger reflection " + str(n), "rarity": "EPIC",
            "effect": "Let an established mirror shelter a moving place.", "play_example": "Shelter the drifting raft inside the ferry mirror.", "source": "quest:ascend", "award_kind": "ascension"})
    law["mechanics_display"] += " Shelter a moving place in an established reflection."
    result = game.update("owner-a", state["id"], "ascension-close", state["version"], "The ascension is earned", {"upsert": {"quest_log": [quest], "abilities": [law]}})
    saved = result["campaign"]
    assert saved["character"]["rarity"] == "EPIC" and all(law["rarity"] == "EPIC" for law in saved["abilities"])
    assert saved["abilities"][0]["upgrades"][:len(old_children)] == old_children
    assert saved["character"]["level"] == 1 and saved["character"]["attributes"]["LCK"] == 9
    assert saved["quest_settlements"]["ascend"]["system"]["ascension_picks"] == 2


def test_hidden_growth_caps_and_character_reward_cannot_be_double_applied(engine):
    game, state = start_pair(engine)
    state = game.update("owner-a", state["id"], "fortune-fixture", state["version"], "Prepare the upper-bound fixture", {"character": {"attributes": {"LCK": 20}}})["campaign"]
    quest = level_quest("cap")
    state = game.update("owner-a", state["id"], "cap-offer", state["version"], "Announce the milestone", {"upsert": {"quest_log": [quest]}})["campaign"]
    quest = copy.deepcopy(state["quest_log"][0]); quest["objectives"][0]["status"] = "done"
    with pytest.raises(EngineError, match="server applies"):
        game.update("owner-a", state["id"], "cap-double", state["version"], "Attempt duplicate growth", {"character": {"level": 2}, "upsert": {"quest_log": [quest]}})
    assert engine.get_campaign("owner-a", state["id"])["version"] == state["version"]
    saved = game.update("owner-a", state["id"], "cap-close", state["version"], "Earn the level", {"upsert": {"quest_log": [quest]}})["campaign"]
    assert saved["character"]["level"] == 2 and saved["character"]["attributes"]["LCK"] == 20


def test_maneuver_receipt_preserves_declared_stakes_even_on_bad_advantaged_roll(engine):
    _, state = active(engine)
    random = GameRandom(engine.store, Dice(lambda _: 0), engine)
    request = [{"kind": "maneuver", "label": "Intercept the fleeing commander", "edge": "player",
        "established": "Your superior forces capture the outpost.", "effect": "Catch the commander before escape.",
        "stakes": "The commander escapes through the prepared tunnel."}]
    result = random.roll("owner-a", "declared-scope", request, state["id"])
    receipt = result["results"][0]["result"]
    assert receipt["kept"] == 1 and receipt["outcome"] == "threat"
    assert receipt["established"] == request[0]["established"] and receipt["stakes"] == request[0]["stakes"]
    assert random.roll("owner-a", "declared-scope", request, state["id"]) == result


def test_unique_ascension_with_level_keeps_both_rewards_and_does_not_lower_the_class(engine):
    game = ChatGame(engine)
    draft = game.create("owner-a", "Unique source", "unique-source-create", True, SOVEREIGN)
    changes = build(paired=True, rarity="UNIQUE")
    state = game.update("owner-a", draft["id"], "unique-source-start", 1, "Choose the Unique fixture", changes, True)["campaign"]
    quest = level_quest("unique-source")
    quest["system_reward"]["class_ascension"] = True
    state = game.update("owner-a", state["id"], "unique-source-offer", state["version"], "Announce both rewards", {"upsert": {"quest_log": [quest]}})["campaign"]
    quest = copy.deepcopy(state["quest_log"][0]); quest["objectives"][0]["status"] = "done"
    saved = game.update("owner-a", state["id"], "unique-source-close", state["version"], "Earn both rewards", {"upsert": {"quest_log": [quest]}})["campaign"]
    assert saved["character"]["rarity"] == "UNIQUE" and all(row["rarity"] == "UNIQUE" for row in saved["abilities"])
    assert saved["character"]["level"] == 2 and saved["character"]["attributes"]["LCK"] == 10
    earned = saved["quest_settlements"]["unique-source"]["system"]
    assert earned["core_picks"] == earned["sovereign_picks"] == earned["ascension_picks"] == 2


def test_existing_active_creature_without_new_creation_fields_stays_playable(engine):
    import json
    from app import records
    from app.storage import canonical
    game, state = start_pair(engine)
    with engine.store.transaction() as db:
        row = records.get(db, "campaigns_v1", {"id": state["id"]})
        old = json.loads(row["data"])
        old["character"].pop("level")
        old["character"]["attributes"]["LCK"] = 5
        old["creation"].pop("setup_version")
        old["world"] = {}
        for law in old["abilities"]:
            law["upgrades"] = []
            law.pop("appearance", None)
        old["sovereignty"]["domain"]["upgrades"] = []
        records.update(db, "campaigns_v1", {"id": state["id"]}, {"data": canonical(old)})
    saved = game.update("owner-a", state["id"], "legacy-still-playable", state["version"], "The guest continues", {"current_location": "The far-bank reflection"})["campaign"]
    assert saved["rules_check"]["ready"] and saved["phase"] == "adventure"
    assert saved["character"]["attributes"]["LCK"] == 5 and "level" not in saved["character"]
    assert saved["current_location"] == "The far-bank reflection"


def test_new_build_requires_visible_power_and_ally_descriptions_before_start(engine):
    game = ChatGame(engine)
    draft = game.create("owner-a", "Descriptive fixture", "appearance-create", True, SOVEREIGN)
    changes = build(paired=True)
    changes["upsert"]["abilities"][0].pop("appearance")
    with pytest.raises(EngineError, match="appearance of Borrow a doorway"):
        game.update("owner-a", draft["id"], "appearance-missing", 1, "Choose the creature", changes, True)
    assert engine.get_campaign("owner-a", draft["id"])["version"] == 1
    changes = build(paired=True)
    changes["sovereignty"]["commanders"] = [{"id": "deputy", "name": "The Glass Porter",
        "abilities": [{"id": "carry", "name": "Open-handed", "effect": "Carries fragile reflections in its palms."}]}]
    with pytest.raises(EngineError, match="what the new General or force looks like"):
        game.update("owner-a", draft["id"], "ally-appearance-missing", 1, "Choose the creature", changes, True)
    changes["sovereignty"]["commanders"][0]["appearance"] = "A broad, translucent porter with lamplight trapped in its hands."
    saved = game.update("owner-a", draft["id"], "appearance-complete", 1, "Choose the creature", changes, True)["campaign"]
    assert saved["rules_check"]["ready"] and saved["creation"]["setup_version"] == SAVED_BOARD_SETUP
