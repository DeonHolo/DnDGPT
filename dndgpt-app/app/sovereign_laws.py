"""Saved records for Sovereign Laws. The GM resolves the fictional maneuver."""

from .rules import RARITIES
from .sovereign_play import records, require, words

SCOPES = {"personal", "origin", "title", "domain", "general", "forces"}
SELECTIONS = {"class_offers": 12, "other_offers": 6, "picks": 2}
SAVED_BOARD_SETUP = 4
OPENING_BOARDS = {
    "opening-class": "class", "opening-core": "personal", "opening-sovereign": "sovereign",
    "opening-title": "title", "opening-origin": "origin",
}
EMBODIMENTS = {"mobile", "bound", "distributed"}
LEGACY_CONTROLS = {"sovereign_awards", "sovereign_development", "spend_sovereign_evolution",
                   "sovereign_battle", "spend_personal_upgrades", "spend_evolution_credit",
                   "personal_power_exception"}
CHARACTER_FIELDS = {"name", "class_name", "rarity", "attributes", "story_summary", "appearance",
                    "biography", "ancestry", "ancestry_description", "level"}


def initial():
    return {"domain": {"id": "domain", "name": "Unestablished domain", "capabilities": []},
            "commanders": [], "formations": [], "operations": [], "fronts": []}


def selection_policy(state):
    return {**SELECTIONS, **state.get("creation", {}).get("selection_policy", {})}


def identities(state, scope):
    creation = state["creation"]
    if scope + "s" in creation:
        return creation[scope + "s"]
    return [creation[scope]] if creation.get(scope) else []


def world_ready(state):
    world = state.get("world", {})
    return words(world.get("summary"), 12000) and (words(world.get("earth_connection"), 6000) or words(world.get("setting_override")))


def merge_selection_boards(previous, patch):
    boards = records(previous, "Saved selection boards", 1000)
    for key, board in records(patch, "Selection board updates").items():
        boards[key] = {**boards.get(key, {}), **board}
    return list(boards.values())


def validate_selections(before, state):
    policy = state["creation"].get("selection_policy", {})
    require(type(policy) is dict and set(policy) <= SELECTIONS.keys() and
            all(type(value) is int and 1 <= value <= 20 for value in policy.values()),
            "Selection preferences need bounded offer and pick counts")
    policy = selection_policy(state)
    require(policy["picks"] <= policy["other_offers"], "Picks must fit the offered board")
    durable = before["creation"].get("setup_version", 1) >= SAVED_BOARD_SETUP
    previous = {row["id"]: row for row in before["creation"].get("selection_boards", [])}
    for board in records(state["creation"].get("selection_boards", []), "Selection boards", 1000).values():
        require(type(board.get("kind")) is str and board["kind"] in {"class", "origin", "title", "personal", "sovereign", "identity", "major"} and
                type(board.get("complete", False)) is bool,
                "Name the selection board's purpose")
        old = previous.get(board["id"])
        if durable and board["id"] in OPENING_BOARDS:
            require(board["kind"] == OPENING_BOARDS[board["id"]], "Keep the opening board's purpose")
        require(not old or old["kind"] == board["kind"], "Keep the issued board's purpose")
        offers = records(board.get("offers"), "Selection offers", 20)
        issued = selection_policy(before) if old else policy
        count = old.get("offer_count") if old and "offer_count" in old else issued["class_offers"] if board["kind"] == "class" else issued["other_offers"]
        require(len(offers) == count and all(words(row.get("name")) and row.get("rarity") in RARITIES for row in offers.values()),
                "Offer the complete board with each candidate's name and rolled rarity")
        if durable and old:
            require(board["offers"] == old["offers"], "Keep the issued offers and their original rarity rolls")
            if before["phase"] == "adventure" and old.get("complete"):
                for field in ("complete", "selected_ids"):
                    require(board.get(field) == old.get(field), "Keep the recorded selection after it is applied")
        if durable:
            require(all(words(row.get("summary"), 600) and words(row.get("play_example"), 600)
                        for row in offers.values()),
                    "Give each offer a short effect and a concrete example of how it changes play")
            if board["id"] == "opening-class":
                require(world_ready(state), "Save the world introduction before issuing the class choices")
                require(all(len(row["id"]) <= 118 and type(row.get("embodiment")) is str and row["embodiment"] in EMBODIMENTS and
                            all(words(row.get(key), 160) for key in ("form", "domain", "drive"))
                            for row in offers.values()), "Describe each offered body, Domain and motive")
                modes = {row["embodiment"] for row in offers.values()}
                requested = state["creation"].get("class_embodiment")
                require((not requested and (len(offers) < 3 or modes == EMBODIMENTS)) or modes == {requested},
                        "Offer mobile, bound and distributed bodies unless the player requested one form of embodiment")
                require(all(len({row[field].strip().casefold() for row in offers.values()}) == len(offers)
                            for field in ("name", "form", "drive", "play_example")),
                        "Give each offered class a distinct body and motive")
        picked = board.get("selected_ids", [])
        expected = old.get("pick_count") if old and "pick_count" in old else 1 if board["kind"] == "class" else issued["picks"]
        deferred_at_start = (before["phase"] == "adventure" and old and old.get("complete")
                             and not old.get("selected_ids"))
        deferred = (board["id"] == "opening-title" and durable
                    and (state["creation"].get("title_declined") is True or deferred_at_start))
        require(type(picked) is list and all(type(key) is str and key in offers for key in picked) and
                len(picked) == len(set(picked)) and len(picked) <= expected and
                (not board.get("complete") or (not picked if deferred else len(picked) == expected)),
                "Complete the board with its selected picks")
        board.update(offer_count=count, pick_count=expected, selected_ids=picked)


def opening_board_gaps(state):
    creation = state["creation"]
    if creation.get("setup_version", 1) < SAVED_BOARD_SETUP:
        return []
    boards = {board["id"]: board for board in creation.get("selection_boards", [])}
    character = state["character"]
    applied = {
        "class": [{"name": character["class_name"], "rarity": character["rarity"]}],
        "origin": identities(state, "origin"), "title": identities(state, "title"),
        "personal": [], "sovereign": [],
    }
    for scope, owner in owners(state):
        if scope in {"personal", "domain", "general", "forces"}:
            group = "personal" if scope == "personal" else "sovereign"
            applied[group].extend(row for row in owner.get("upgrades", []) if row.get("source") == "Creation")
    missing = []
    for key, kind in OPENING_BOARDS.items():
        board = boards.get(key, {})
        if not board.get("complete"):
            missing.append(key.removeprefix("opening-") + " choices")
            continue
        offers = {offer["id"]: offer for offer in board["offers"]}
        selected_ids = board.get("selected_ids", [])
        if kind in {"personal", "sovereign"} and {item.get("id") for item in applied[kind]} - set(selected_ids):
            missing.append("keep only selected starting " + key.removeprefix("opening-") + " upgrades")
        for selected in selected_ids:
            offer = offers[selected]
            if not any(item.get("name") == offer["name"] and item.get("rarity") == offer["rarity"] and
                       (kind == "class" or item.get("id") == selected) for item in applied[kind]):
                missing.append("apply " + offer["name"])
            if kind == "class" and (creation.get("sovereign_body") or {}).get("mode") != offer["embodiment"]:
                missing.append("use the chosen class's form of embodiment")
    return missing


def world_cast(state):
    """The published class premises become stable world identities after selection."""
    if state["phase"] != "adventure" or state["creation"].get("setup_version", 1) < SAVED_BOARD_SETUP:
        return []
    known = {actor["id"] for actor in state.get("campaign_life", {}).get("actors", [])}
    for board in state["creation"].get("selection_boards", []):
        if board["id"] == "opening-class" and board.get("complete"):
            return [{**{key: offer[key] for key in ("name", "rarity", "form", "domain", "drive", "embodiment",
                                                   "summary", "play_example")},
                     "id": "sovereign:" + offer["id"],
                     "introduced": "sovereign:" + offer["id"] in known}
                    for offer in board["offers"] if offer["id"] not in board["selected_ids"] and "form" in offer]
    return []


def selected_upgrade_examples(state):
    examples = {}
    for board in state["creation"].get("selection_boards", []):
        if board["kind"] not in {"personal", "sovereign", "identity", "major"} or not board.get("complete"):
            continue
        for offer in board["offers"]:
            if offer["id"] in board.get("selected_ids", []):
                examples[(offer["id"], offer["name"], offer["rarity"])] = offer.get("play_example")
    return examples


def kit_check(state):
    creation, character = state["creation"], state["character"]
    count = selection_policy(state)["picks"] if creation.get("selection_policy") else 1
    established = state["phase"] == "adventure"
    picks_by_board = {board["id"]: board.get("pick_count", count)
                      for board in creation.get("selection_boards", [])}
    core_picks = picks_by_board.get("opening-core", selection_policy(state)["picks"])
    sovereign_picks = picks_by_board.get("opening-sovereign", selection_policy(state)["picks"])
    origin_picks = picks_by_board.get("opening-origin", count)
    title_picks = picks_by_board.get("opening-title", count)
    core = sum(len(row.get("upgrades", [])) for row in state["abilities"])
    sovereign = sum(len(owner.get("upgrades", [])) for scope, owner in owners(state)
                    if scope in {"domain", "general", "forces"})
    missing = []
    for label, ready in (
        ("chosen body", bool(creation.get("sovereign_body"))),
        ("four core Laws", len(state["abilities"]) == 4),
        (str(origin_picks) + " Origin traits and their abilities", bool(identities(state, "origin")) if established else len(identities(state, "origin")) == origin_picks),
        (str(title_picks) + " Titles or a choice to defer them", (bool(identities(state, "title")) if established else len(identities(state, "title")) == title_picks) or creation.get("title_declined") is True),
        ("actual Domain", words(state["sovereignty"]["domain"].get("description"))),
        ("actual rarity", character.get("rarity") in RARITIES),
        ("world introduction and Earth connection", established or creation.get("setup_version", 1) < 2 or world_ready(state)),
        (str(core_picks) + " starting core-power upgrades", established or core >= core_picks),
        (str(sovereign_picks) + " starting Sovereign upgrades", established or sovereign >= sovereign_picks),
    ):
        if not ready:
            missing.append(label)
    if not established:
        missing.extend(opening_board_gaps(state))
    if not established and creation.get("setup_version", 1) >= 3:
        for scope, owner in owners(state):
            if scope == "personal":
                visible = owner.get("appearance") or owner.get("visual_description") or owner.get("manifestation")
            elif scope in {"domain", "general", "forces"}:
                visible = owner.get("appearance") or owner.get("description")
            else:
                continue
            if not words(visible, 6000):
                missing.append("appearance of " + owner.get("name", "the selected power"))
    return {"required": True, "ready": not missing, "missing": missing}


def settle_growth(state, package):
    """Called only once per quest payout, inside the saved-turn transaction."""
    earned = {}
    character = state["character"]
    if "level_up" in package:
        character["level"] = character.get("level", 1) + 1
        character["attributes"]["LCK"] = min(20, character["attributes"]["LCK"] + 1)
        terms = package["level_up"]
        earned.update(level=character["level"], core_picks=terms["core_picks"],
                      sovereign_picks=terms["sovereign_picks"],
                      major_picks=terms["major_picks"] if character["level"] % 4 == 0 else 0)
    if "class_ascension" in package:
        current = RARITIES.index(character["rarity"])
        promoted = RARITIES[min(len(RARITIES) - 1, current + 1)]
        character["rarity"] = promoted
        for law in state["abilities"]:
            law["rarity"] = promoted
        earned.update(class_rarity=promoted, ascension_picks=package["class_ascension"]["picks"])
    return earned


def owners(state):
    s, creation = state["sovereignty"], state["creation"]
    for key in ("origin", "title"):
        for item in identities(state, key):
            yield key, item
    yield "domain", s["domain"]
    for scope, group in (("personal", state["abilities"]), ("general", s["commanders"]),
                         ("forces", s["formations"])):
        for row in group:
            yield scope, row


def validate(before, state, changes, correction=False):
    creation, character = state["creation"], state["character"]
    requested = creation.get("class_embodiment")
    require(requested is None or type(requested) is str and requested in EMBODIMENTS,
            "Use mobile, bound or distributed for the player's explicit body preference")
    if any(board["id"] == "opening-class" for board in before["creation"].get("selection_boards", [])):
        require(requested == before["creation"].get("class_embodiment"), "Keep the issued class board's body preference")
    validate_selections(before, state)
    require(not LEGACY_CONTROLS.intersection(changes) and not state["level_up_freeze"],
            "Save the named development on its owner under Sovereign Laws")
    require(set(character) <= CHARACTER_FIELDS and character.get("rarity") in RARITIES and
            set(character.get("attributes", {})) == {"LCK"} and 1 <= character["attributes"]["LCK"] <= 20,
            "Sovereign Laws records Luck and the creature's actual capabilities")
    require(type(character.get("level", 1)) is int and character.get("level", 1) >= 1, "Use a positive character level")
    require(not any(state["equipment"].values()), "Record who holds or houses gear in inventory")

    body = creation.get("sovereign_body")
    if body is not None:
        require(type(body) is dict and body.get("mode") in ("mobile", "bound", "distributed") and
                all(words(body.get(key)) for key in ("form", "description", "reach", "perception")),
                "Describe the creature's form, reach and senses")
        if body["mode"] == "bound":
            require(words(body.get("core_location")), "A bound creature needs its fixed locus")

    require(type(creation.get("title_declined", False)) is bool and
            not (creation.get("title_declined") and identities(state, "title")), "Choose Titles or defer them")
    for scope, history in (("origin", ("history",)), ("title", ("deed", "recognition"))):
        for item in records(identities(state, scope), scope.title() + " records").values():
            require(all(words(item.get(key)) for key in ("id", "name", "effect", *history)) and
                    item.get("rarity") in RARITIES, "Record the " + scope + " and the ability it grants")

    for law in records(state["abilities"], "Core Laws", 4).values():
        require(words(law.get("name")) and words(law.get("mechanics_display")) and words(law.get("flavor_text")) and
                law.get("rarity") == character["rarity"], "Each Law needs a usable effect, flavor and the class grade")

    s = state["sovereignty"]
    require(s.keys() == initial().keys(), "Use the Sovereign Laws Domain and allies records")
    domain = s["domain"]
    require(type(domain) is dict and words(domain.get("id")) and words(domain.get("name")) and
            not {"level", "next_milestone", "limits"}.intersection(domain), "Describe a Domain with actual capabilities")
    for key in ("capabilities", "holdings", "assets", "zones", "encounters"):
        records(domain.get(key, []), "Domain " + key)
    for key in ("commanders", "formations", "operations", "fronts"):
        records(s[key], key)

    previous = {(scope, owner["id"]): owner for scope, owner in owners(before)}
    current = {(scope, owner["id"]): owner for scope, owner in owners(state)}
    durable = creation.get("setup_version", 1) >= SAVED_BOARD_SETUP
    examples = selected_upgrade_examples(state) if durable else {}
    quests = {quest["id"]: quest for quest in state["quest_log"]}
    quest_awards = {}
    for (scope, owner_id), owner in current.items():
        require(words(owner.get("name")), "Name the owner of the capability")
        if scope in {"general", "forces"}:
            records(owner.get("abilities", []), "Ally abilities")
            if (scope, owner["id"]) not in previous:
                require(words(owner.get("appearance") or owner.get("description"), 6000),
                        "Describe what the new General or force looks like")
        for upgrade in records(owner.get("upgrades", []), "Earned developments", 1000).values():
            require(all(words(upgrade.get(key)) for key in ("name", "effect", "source")) and
                    upgrade.get("rarity") in RARITIES, "Record the named upgrade, effect, source and rarity")
            old_upgrades = previous.get((scope, owner_id), {}).get("upgrades", [])
            if durable and not correction and not any(row["id"] == upgrade["id"] for row in old_upgrades):
                example = examples.get((upgrade["id"], upgrade["name"], upgrade["rarity"]))
                if example:
                    upgrade["play_example"] = example
                require(words(upgrade.get("play_example"), 600),
                        "Show the new move unlocked by " + upgrade["name"])
            if upgrade["source"].startswith("quest:"):
                quest_id = upgrade["source"].removeprefix("quest:")
                quest = quests.get(quest_id, {})
                reward = quest.get("system_reward", {}).get("development", {}) if quest.get("quest_schema") == 1 else {}
                package = quest.get("system_reward", {})
                earned = state.get("quest_settlements", {}).get(quest_id, {}).get("system", {})
                growth = "level_up" in package or "class_ascension" in package
                kind = upgrade.get("award_kind", "core") if scope == "personal" else "sovereign"
                if growth:
                    maximum = earned.get(kind + "_picks", 0) if scope in {"personal", "domain", "general", "forces"} else 0
                    budget = (quest_id, kind)
                else:
                    maximum = reward.get("picks", 1) if reward.get("scope") == scope else 0
                    budget = (quest_id, "development")
                quest_awards[budget] = quest_awards.get(budget, 0) + 1
                require(quest.get("status") == "completed" and quest_awards[budget] <= maximum,
                        "Apply the completed quest's promised development picks once, to their actual owners")

    if before["phase"] == "adventure" and not correction:
        for key, owner in previous.items():
            old_upgrades = {row["id"]: row for row in owner.get("upgrades", [])}
            updated = {row["id"]: row for row in current.get(key, {}).get("upgrades", [])}
            require(all(updated.get(child) == row for child, row in old_upgrades.items()) and
                    (key in current or key[0] in {"general", "forces"} and not old_upgrades),
                    "Keep established Laws, identity, Domain and earned development history")


def complete(state):
    check = kit_check(state)
    require(check["ready"], "Complete the Sovereign build: " + ", ".join(check["missing"]))
    if state["phase"] == "adventure" and state["creation"].get("setup_version", 1) >= SAVED_BOARD_SETUP:
        # Ascension can change the selected class grade after the opening board closed.
        boards = {board["id"]: board for board in state["creation"].get("selection_boards", [])}
        require(all(boards.get(key, {}).get("complete") for key in OPENING_BOARDS),
                "Keep the completed opening choices with the campaign")
