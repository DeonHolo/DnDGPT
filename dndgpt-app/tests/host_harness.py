"""TEST ONLY: simulated MCP Apps host + real authenticated transport + disposable DB.

Run from dndgpt-app: python -m uvicorn tests.host_harness:app --host 127.0.0.1 --port 8766
Never deploy this module. Its signing key, user, and data are test fixtures.
"""
from contextlib import asynccontextmanager
import json
from pathlib import Path
import tempfile
import time

from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
import httpx
import jwt

from app.auth import AuthConfig, JwtVerifier, owner_id
from app.server import create_app
from app.storage import canonical

HERE = Path(__file__).resolve().parent
TEMP = tempfile.TemporaryDirectory(prefix="dndgpt-fixture-")
CONFIG = AuthConfig("https://fixture-idp.example.test", "https://fixture-idp.example.test/jwks",
                    "http://127.0.0.1:8766/mcp")
KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)
VERIFIER = JwtVerifier(CONFIG, key_provider=lambda _: KEY.public_key())
TOKEN = jwt.encode({"iss": CONFIG.issuer, "aud": CONFIG.resource_url, "sub": "ui-test-fixture",
                    "exp": int(time.time()) + 7200, "scope": "campaign:read campaign:write"},
                   KEY, algorithm="RS256")
INNER = create_app(Path(TEMP.name) / "fixture.sqlite3", CONFIG, VERIFIER)
OWNER = None
CAMPAIGN_ID = None
AVAILABLE = True
SOVEREIGN_ID = None
EMBODIED_ID = None


@asynccontextmanager
async def lifespan(app):
    global OWNER, CAMPAIGN_ID
    async with INNER.router.lifespan_context(INNER):
        OWNER = owner_id(await VERIFIER.verify_token(TOKEN))
        engine = INNER.state.engine
        state = engine.create_sandbox(OWNER, "UI test fixture", "browser-create-001")
        CAMPAIGN_ID = state["id"]
        # Deliberately labeled renderer fixtures, never available as player powers.
        state["abilities"] = [{"id": "fixture-bolt", "name": "Fixture Bolt", "rarity": "RARE",
            "activation": "Action", "status": "UNAVAILABLE", "status_reason": "Display fixture only",
            "mp_cost": 4, "simple": "A test card for nested expansion.",
            "mechanics": "Renderer fixture; no executable combat mechanics.",
            "range": "10 m", "range_display": "Near · unobstructed target",
            "mechanics_display": "Renderer fixture for a Near target; no executable combat mechanics.",
            "evolutions": [{"id": "fixture-evolution", "name": "Fixture Evolution", "rarity": "EPIC",
                            "mechanics": "Integrated display fixture, not a separate activation.",
                            "private_roll": "HIDDEN_UPGRADE_RECEIPT"}],
            "imprints": [{"id": "fixture-imprint", "name": "Fixture Imprint", "rarity": "COMMON",
                          "mechanics": "Background-child display fixture."}]}]
        for identity, label, activation, group in (
            ("fixture-guard", "Fixture Guard", "REACTION", None),
            ("fixture-passive", "Fixture Awareness", "PASSIVE", None),
            ("fixture-survey", "Fixture Survey", "Action", "Exploration & Utility")):
            state["abilities"].append({"id": identity, "name": label, "activation": activation,
                "group": group, "rarity": "COMMON", "status": "UNAVAILABLE",
                "status_reason": "Display fixture only", "simple": "Subtab renderer fixture.",
                "mechanics": "Display only; no usable power or campaign acquisition."})
        blade = {"id": "fixture-blade", "name": "Fixture Wayfarer's Blade", "rarity": "RARE",
                 "summary": "Two-handed weapon · display fixture", "weight_kg": 2.4,
                 "description": "An item renderer sample, not acquired campaign equipment.",
                 "stats": {"Attack": "+2 (display fixture)"},
                 "effects": ["No executable item mechanics."], "requirements": "STR 5 (fixture)",
                 "rarity_roll": "PRIVATE_RARITY_RECEIPT_99173"}
        state["equipment"]["Main Hand"] = blade
        state["equipment"]["Off-Hand"] = "fixture-blade"
        state["inventory"] = [blade,
            {"id": "fixture-charm", "name": "Fixture Cartographer's Charm", "rarity": "UNCOMMON",
             "summary": "A keepsake for testing recorded details", "weight_kg": 0.2,
             "description": "A renderer fixture; no campaign acquisition.",
             "charges": {"remaining": 0, "maximum": 3}, "quest_item": True,
             "stats": {"Navigation": "+1 (fixture)", "private_roll": "HIDDEN_NESTED_RECEIPT"}},
            "Uncatalogued fixture keepsake",
            {"id": "fixture-untrusted", "name": "<img src=x onerror=alert('fixture')>",
             "description": "<script>Untrusted fixture text</script>"}]
        state["supplies"] = [{"name": "Fixture trail rations", "quantity": 3, "uses": 3, "bulk": "Light"}]
        state["quest_log"] = [
            {"id": "fixture-crossing", "quest_schema": 1, "name": "Reopen the crossing", "quest_type": "Side quest",
             "finish_condition": "The crossing is passable and the keeper is safe.", "status": "active",
             "objectives": [{"id": "beams", "text": "Clear the fallen beams", "current": 1, "target": 2, "status": "in_progress"},
                            {"id": "keeper", "text": "Bring the keeper to safety", "status": "done"},
                            {"id": "bell", "text": "Recover the bell", "optional": True}],
             "system_reward": {"xp": 50, "currency": {"crowns": 80}, "evolution_credits": 1},
             "contract_payment": {"creditor": "The keeper", "condition": "Return to the lodge", "reward": {"currency": {"crowns": 20}}}},
            {"id": "fixture-finished", "quest_schema": 1, "name": "Light the watchtower", "status": "completed",
             "finish_condition": "The signal fire is lit.", "objectives": [{"id": "fire", "text": "Light the signal fire", "status": "done"}],
             "system_reward": {"xp": 20}, "reward_status": "settled"}]
        state["reward_credits"] = {"earned": 1, "spent": []}
        state["character"].update(ancestry="Stoneborn", ancestry_description="An upright humanlike people with ridged ears and gray, flecked skin. This is a disposable identity fixture.")
        with engine.store.transaction() as db:
            state["version"] += 1
            engine._append(db, state, {"kind": "test_fixture_seed", "result": "UI renderer test data only"})
            db.execute("UPDATE campaigns_v1 SET version=?,data=? WHERE id=?",
                       (state["version"], canonical(state), CAMPAIGN_ID))
        from app.gallery import Gallery
        from app.scenes import SCENES
        import base64
        art = next(scene for scene in SCENES if scene.get("asset"))
        data = (HERE.parent / "app/assets" / art["asset"]).read_bytes()
        Gallery(engine).save(OWNER, CAMPAIGN_ID, "fixture-gallery-seed", "At the woodland crossing",
            caption="Existing dashboard artwork, retained here as a disposable Gallery fixture.", source_kind="upload",
            credit="DnDGPT dashboard artwork fixture; see the project artwork credits.",
            image_data=base64.b64encode(data).decode())
        yield
    TEMP.cleanup()


app = FastAPI(lifespan=lifespan)


@app.get("/test-host")
def test_host():
    return FileResponse(HERE / "host.html")


@app.get("/test-dnd")
def test_dnd():
    return FileResponse(HERE / "dnd2024.html")


@app.post("/test-dnd-fixture")
def dnd_fixture():
    from .test_dnd2024 import sheet, adventure
    from app.chat_game import ChatGame
    from app.library import Library
    stamp = str(time.time_ns())
    engine = INNER.state.engine
    library = Library(engine)
    entry = library.save(OWNER, "browser-character-"+stamp, "character", sheet("Mira", "Fighter", 3))["entry"]
    pack = library.save(OWNER, "browser-adventure-"+stamp, "adventure", adventure())["entry"]
    game = ChatGame(engine)
    state = game.create(OWNER, "The Broken Waystone · disposable test", "browser-dnd-"+stamp, True, "dnd-2024")
    fighter = sheet("Mira", "Fighter", 3); fighter["classes"][0]["subclass"] = "Champion"
    wizard = sheet("Iria", "Wizard", 3); wizard.update(role="companion", controller="gm")
    state = game.update(OWNER, state["id"], "browser-prepare-"+stamp, 1, "Prepare the test party", {
        "party": [fighter, wizard], "hero_id": fighter["id"], "party_mode": "party",
        "adventure": {"id": pack["id"], "version": 1, "current_section": "arrival"},
        "opening_preview": "The party arrives at the broken waystone.", "current_location": "The old road, Sword Coast"}, True)["campaign"]
    return {"campaign": state, "entry": library.summary(entry)}


@app.post("/test-dnd-record")
async def record_dnd(request: Request):
    result = await request.json()
    result["environment"] = "In-app browser, local simulated MCP host, authenticated transport and disposable SQLite campaigns; not native ChatGPT or an Android app"
    output = HERE.parent / "test-results/dnd2024-browser.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    return {"recorded": True}


@app.get("/test-widget")
def test_widget():
    from app.presentation import dashboard_html
    return HTMLResponse(dashboard_html())


# Identical public-art route to production; all player state stays in disposable fixtures.
from app.artwork import router as artwork_router
app.include_router(artwork_router)


@app.get("/test-player-view")
def test_player_view():
    return FileResponse(HERE / "player_view.html")


@app.get("/test-search")
def test_search_page():
    return FileResponse(HERE / "dashboard_search.html")


@app.get("/test-roster")
def test_roster_page():
    return FileResponse(HERE / "roster_sovereignty.html")


@app.post("/test-roster-record")
async def test_roster_record(request: Request):
    output = HERE.parent / "test-results/roster-sovereignty.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(await request.json(), indent=2) + "\n", encoding="utf-8")
    return {"saved": True}


@app.post("/test-search-record")
async def test_search_record(request: Request):
    output = HERE.parent / "test-results/dashboard-search.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(await request.json(), indent=2) + "\n", encoding="utf-8")
    return {"saved": True}


@app.get("/test-journal-media")
def test_journal_media():
    return FileResponse(HERE / "journal_media.html")


@app.get("/test-sovereign")
def test_sovereign_page():
    return FileResponse(HERE / "sovereign.html")


@app.get("/test-laws")
def test_laws_page():
    return FileResponse(HERE / "sovereign_laws.html")


@app.post("/test-laws-fixture")
def laws_fixture():
    from .test_sovereign_laws import build, level_quest, offer
    from app.chat_game import ChatGame
    stamp = str(time.time_ns())
    game = ChatGame(INNER.state.engine)
    draft = game.create(OWNER, "Reflections · disposable Laws fixture", "laws-browser-" + stamp, True, "sovereign-system")
    changes = build(paired=True)
    changes["sovereignty"]["domain"]["appearance"] = "Tall silver windows line the inn's timber balconies; their reflections open onto a second shoreline."
    changes["sovereignty"]["commanders"] = [{"id": "porter", "name": "The Glass Porter",
        "appearance": "A broad, translucent porter with a brass lantern glowing inside its chest.",
        "capabilities": ["Open-handed: Carries fragile reflections in its palms.",
            {"id": "shade", "title": "Shelter a candle", "text": "Its glass ribs shelter a guest's candle from the wind."},
            {"id": "empty", "name": "An unfinished description"}],
        "abilities": [{"id": "route", "name": "A remembered route", "effect": "Traces the path a reflected traveler took."}],
        "upgrades": [{"id": "porter-glow", "name": "A light for every guest", "rarity": "RARE",
            "effect": "The porter's inner lantern can guide a lost guest through reflected mist.",
            "play_example": "Guide the lost courier through the mist when the bridge disappears.",
            "source": "Creation"}]}]
    porter_upgrade = changes["sovereignty"]["commanders"][0]["upgrades"][0]
    changes["sovereignty"]["domain"]["upgrades"].pop(0)
    board = next(row for row in changes["creation"]["selection_boards"] if row["id"] == "opening-sovereign")
    board["selected_ids"][0] = porter_upgrade["id"]
    board["offers"][0] = offer(porter_upgrade["id"], porter_upgrade["name"], summary=porter_upgrade["effect"],
                              play_example=porter_upgrade["play_example"])
    changes["upsert"]["inventory"] = [{"id": "lantern", "name": "The guest lantern", "rarity": "RARE",
        "holder": "Glass moths", "effect": "Stores a reflection of sunlight for a dark passage."}]
    changes["sovereignty"]["fronts"] = [{"id": "creek", "name": "The broken creek bridge",
        "status": "active", "objective": "Bring the guest safely across the creek"}]
    milestone = level_quest("browser-refuge")
    milestone.update(name="Shelter the creek travelers", finish_condition="Guide every stranded traveler into the inn.")
    changes["upsert"]["quest_log"] = [milestone]
    changes["creation"]["selection_boards"].append({
        "id": "later-choices", "kind": "sovereign", "offers": [
            offer("ferry-" + str(n), "Borrow a ferry window" if n == 0 else "Ferry development " + str(n))
            for n in range(6)], "selected_ids": [], "complete": False,
    })
    changes["continuity"] = {
        "outcome": "The Glass Moths found travelers on the far shore.",
        "pending_decision": "Choose how the travelers will reach the inn.",
        "scene_card": {"title": "The Ferry in the Window",
                       "paragraphs": ["The Glass Moths, each bright as a coin, settle in the ferry's window."],
                       "glossary": [{"term": "Glass Moths", "category": "Minions", "rarity": "RARE",
                                     "description": "The inn's flock signals by turning reflected light."}],
                       "choices": [{"title": "Talk through the ferry window"}, {"title": "Signal across the creek"}],
                       "results": ["The flock has eyes on the far shore."]},
    }
    return game.update(OWNER, draft["id"], "laws-browser-start-" + stamp, 1, "Accept the reflection creature", changes, True)


@app.post("/test-laws-record")
async def record_laws(request: Request):
    result = await request.json()
    result["environment"] = "In-app browser, simulated host, real authenticated transport, disposable SQLite campaign"
    output = HERE.parent / "test-results/sovereign-laws-browser.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return {"saved": True}


@app.get("/test-living")
def test_living_page():
    return FileResponse(HERE / "living.html")


@app.post("/test-living-fixture")
def living_fixture():
    from app.chat_game import ChatGame
    from app import records
    from .test_campaign_life import opening, quest
    engine = INNER.state.engine
    game = ChatGame(engine)
    output = {}
    for selected in ("age-of-convergence", "sovereign-system"):
        from app.sovereign_play import PROFILE
        state = game.create(OWNER, "Living demo · "+selected, "living-fixture-"+selected+"-"+str(time.time_ns()), True, selected,
                            sovereign_ruleset=PROFILE if selected == "sovereign-system" else None)
        with engine.store.transaction() as db:
            raw = engine._get(db, OWNER, state["id"])
            raw.update(phase="adventure", paused=False)
            records.update(db, "campaigns_v1", {"id": raw["id"]}, {"data": canonical(raw)})
        patch = opening()
        if selected == "sovereign-system":
            patch["sovereignty"] = {
                "commanders": [{"id": "own-general", "name": "The returning scout", "abilities": []},
                               {"id": "enemy-general", "name": "PRIVATE_GENERAL", "side": "enemy", "abilities": []}],
                "fronts": [{"id": "secret-front", "name": "PRIVATE_FRONT", "known": False, "objective": "Unrevealed enemy pressure",
                            "target_progress": 2, "status": "active"}],
                "operations": [{"id": "returned", "name": "West road scouts", "commander_id": "own-general", "formation_ids": [],
                                "objective": "Scout the road", "mandate": "Return with observations", "started_at": 0, "due_at": 0,
                                "status": "completed", "outcome": "The scouts returned with a clear-road report."},
                               {"id": "secret-mission", "name": "PRIVATE_OPERATION", "commander_id": "enemy-general", "formation_ids": [],
                                "objective": "Unrevealed mission", "mandate": "Hidden orders", "started_at": 0, "due_at": 60, "status": "active"}]}
        q = quest(); q["objectives"][0]["status"] = "done"
        patch["upsert"]["quest_log"] = [q]
        patch["life_updates"]["places"].append({"id": "bridge", "name": "The restored bridge", "kind": "holding", "description": "A crossing repaired during the quest.", "links": ["quay"]})
        patch["life_updates"]["places"][0]["links"] = ["bridge"]
        patch["life_updates"]["events"] += [
            {"id": "private-plan", "kind": "observation", "subject_id": "captain", "source_id": "encounter", "memory_id": "private", "summary": "PRIVATE_TACTICAL_PLAN", "known_to_player": False},
            {"id": "relationship", "kind": "relationship", "subject_id": "captain", "source_id": "encounter", "stance": "wary", "summary": "The captain accepted a truce after the rescue."},
            {"id": "ferry", "kind": "place_change", "subject_id": "quay", "source_id": "bell", "summary": "The ferry landing reopens.", "controller": "The ferry keeper", "feature": {"id": "ferry", "name": "Working ferry", "description": "Passage to the far bank is available."}},
            {"id": "aftermath", "kind": "quest_aftermath", "subject_id": "quay", "source_id": "bell", "quest_id": "bell", "summary": "The keeper resumes crossings after you return the bell."}]
        state = game.update(OWNER, state["id"], "life-demo-seed", state["version"], "Disposable presentation fixture", patch)["campaign"]
        output[selected] = state
    return output


@app.post("/test-living-record")
async def record_living(request: Request):
    result = await request.json()
    (HERE.parent / "test-results").mkdir(exist_ok=True)
    (HERE.parent / "test-results/living-browser.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return {"recorded": True}


@app.post("/test-sovereign-draft-fixture")
def sovereign_draft_fixture():
    from app.chat_game import ChatGame
    game = ChatGame(INNER.state.engine)
    from app.sovereign_play import PROFILE
    state = game.create(OWNER, "Sovereign starting powers · disposable draft", "draft-powers-"+str(time.time_ns()), True,
                        "sovereign-system", sovereign_ruleset=PROFILE)
    powers = [{"id": role, "name": "Fixture "+role+" power", "scope": "sovereign", "sovereign_role": role,
               "source": "Class", "rarity": "UNIQUE", "activation": "Passive",
               "mechanics": "A recorded starting-power renderer fixture.", "flavor_text": "The domain answers."}
              for role in ("domain", "general", "army")]
    return game.update(OWNER, state["id"], "draft-power-seed", state["version"], "Record disposable starting-power fixtures", {"upsert": {"abilities": powers}})


@app.post("/test-sovereign-fixture")
def sovereign_fixture():
    global SOVEREIGN_ID
    if SOVEREIGN_ID is not None:
        return {"id": SOVEREIGN_ID}
    from .test_sovereign import fixture_state, milestone
    from app import records
    engine = INNER.state.engine
    prepared = fixture_state(engine)
    SOVEREIGN_ID = prepared["id"]
    with engine.store.transaction() as db:
        state = engine._get(db, "owner-a", SOVEREIGN_ID)
        # Move this disposable fixture to the authenticated browser fixture owner.
        records.update(db, "campaigns_v1", {"id": SOVEREIGN_ID}, {"owner": OWNER})
        state.update(phase="adventure", paused=False, version=2)
        state["character"].update(name="The awakened sovereign", class_name="Wandering Fortress", rarity="UNIQUE")
        state["sovereignty"] = prepared["sovereignty"]
        state["sovereignty"]["domain"]["next_milestone"] = milestone()
        for objective in state["sovereignty"]["domain"]["next_milestone"]["objectives"]:
            objective["status"] = "done"
        power = {"id": "gate", "name": "Open the fortress gate", "rarity": "UNIQUE", "activation": "Active", "scope": "sovereign",
                 "simple": "Deploy a formation through an established gate.",
                 "flavor_text": "The fortress opens a road through iron.",
                 "mechanics_display": "Spend 10 MP and your Action to deploy an assigned formation at an established gate.",
                 "upgrades": [{"id": "gate-two", "name": "Twin arrival", "change_display": "Deploy two formations."}]}
        state["abilities"] = [power, {"id": "blade", "name": "Iron sweep", "rarity": "RARE", "activation": "Active", "scope": "personal",
                                      "simple": "Strike an engaged enemy.", "flavor_text": "An iron edge clears the passage.", "mechanics_display": "Use your Action for a melee attack."}]
        state["abilities"] += [{"id": "shell", "name": "Living shell", "rarity": "UNIQUE", "scope": "personal",
                                "simple": "Shape the fortress's armor around your body.", "flavor_text": "Iron plates settle like scales.",
                                "full_rules": "Your living shell provides its recorded defense and can shape a shelter during a rest.",
                                "activation": "Automatic"},
                               {"id": "senses", "name": "Distant senses", "rarity": "EPIC", "scope": "personal",
                                "flavor_text": "The fortress's distant windows become your eyes.",
                                "simple": "Perceive through the fortress's established observation points.",
                                "mechanics_display": "Use your established sensory link to inspect an accessible observation point.",
                                "activation": "Automatic"}]
        state["abilities"].extend({"id": "foundation-"+role, "name": "Fortress "+role, "rarity": "UNIQUE",
                                  "scope": "sovereign", "sovereign_role": role, "activation": "Passive",
                                  "mechanics_display": "The permanent "+role+" foundation.",
                                  "upgrades": [{"id": role+"-growth", "name": role.title()+" growth", "change_display": "Gain a standing capability."}]}
                                 for role in ("domain", "general", "army"))
        commander = state["sovereignty"]["commanders"][0]
        commander.update(level=3, xp=20, xp_total=270, description="An autonomous veteran who directs the fortress guard.",
                         abilities=[{**power, "id": "hold", "name": "Hold the line", "scope": "commander"}])
        engine._append(db, state, {"kind": "test_fixture_seed", "result": "Disposable Sovereign UI data"})
        records.update(db, "campaigns_v1", {"id": SOVEREIGN_ID}, {"version": 2, "data": canonical(state)})
    return {"id": SOVEREIGN_ID}


@app.get("/test-sovereign-state")
def sovereign_state():
    return INNER.state.engine.get_campaign(OWNER, SOVEREIGN_ID)


@app.post("/test-embodied-fixture")
def embodied_fixture():
    global EMBODIED_ID
    if EMBODIED_ID is not None:
        return {"id": EMBODIED_ID}
    from .test_sovereign_embodied import embodied_state
    from app.chat_game import ChatGame
    from app import records
    engine = INNER.state.engine
    prepared = embodied_state(engine)
    created = ChatGame(engine).create(OWNER, "Bound Dominion · disposable preview", "browser-embodied", True, "sovereign-system")
    EMBODIED_ID = created["id"]
    with engine.store.transaction() as db:
        state = engine._get(db, OWNER, EMBODIED_ID)
        for field in ("character", "creation", "sovereignty", "abilities", "equipment", "inventory", "personal_powers"):
            state[field] = prepared[field]
        state.update(phase="adventure", paused=False, current_location="The buried heart chamber")
        state["character"].update(name="The buried heart", class_name="Living Citadel")
        state["inventory"] = [{"id": "core-relic", "name": "Heartstone lens", "rarity": "RARE",
                               "description": "A fitted relic for this disposable renderer fixture.", "effects": "A recorded lens effect."}]
        state["equipment"]["Artifact"] = "core-relic"
        state["version"] += 1
        engine._append(db, state, {"kind": "test_fixture_seed", "result": "Disposable embodied UI data"})
        records.update(db, "campaigns_v1", {"id": EMBODIED_ID}, {"version": state["version"], "data": canonical(state)})
    return {"id": EMBODIED_ID}


@app.get("/test-embodied-state")
def embodied_state_view():
    return INNER.state.engine.get_campaign(OWNER, EMBODIED_ID)


@app.post("/test-sovereign-record")
async def record_sovereign(request: Request):
    result = await request.json()
    result["environment"] = "Local browser, authenticated simulated host and disposable campaigns; not native ChatGPT"
    (HERE.parent / "test-results/sovereign-browser.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return {"saved": True}


@app.post("/test-journal-record")
async def test_journal_record(request: Request):
    result = await request.json()
    result["environment"] = "Local Chromium host simulator; disposable campaign; not native ChatGPT"
    (HERE.parent / "test-results/journal-media-browser.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return {"saved": True}


@app.get("/test-host-connection")
def test_host_connection():
    return FileResponse(HERE / "host_connection.html")


@app.post("/test-host-connection-record")
async def record_host_connection(request: Request):
    report = await request.json()
    (HERE.parent / "test-results/host-connection-browser.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return {"saved": True}


@app.get("/test-legacy-widget")
def test_legacy_widget(neutral: bool = False, partial: bool = False, strict: bool = False):
    """Phone-style bridge only: no standard ui/initialize response is available."""
    from app.presentation import dashboard_html
    shim = """<script>
    window.legacyCalls=[];
    window.openai={displayMode:'inline',toolOutput:{game_id:'age-of-convergence'},widgetState:{game_id:'age-of-convergence'},
      callTool:async(name,args)=>{
        window.legacyCalls.push(name);
        const response=await fetch('/test-rpc',{method:'POST',headers:{'Content-Type':'application/json'},
          body:JSON.stringify({jsonrpc:'2.0',id:Date.now(),method:'tools/call',params:{name,arguments:args}})});
        const data=await response.json();if(data.error)throw Error(data.error.message);return data.result;
      },setWidgetState:value=>{window.openai.widgetState=value},
      sendFollowUpMessage:async({prompt})=>{window.lastFixturePrompt=prompt;return {}},
      requestDisplayMode:async({mode})=>{window.openai.displayMode=mode;return {mode}}
    };
    </script>"""
    if neutral:
        shim = shim.replace("toolOutput:{game_id:'age-of-convergence'}", "toolOutput:{game_id:null,mode_selection_required:true}")
        # Deliberately stale widgetState remains to catch implicit last-mode selection.
    if partial:
        shim = shim.replace("widgetState:{game_id:'age-of-convergence'}", "widgetState:{view_preferences:{layout:'ember'}}")
    if strict:
        shim = shim.replace("window.legacyCalls.push(name);", "window.legacyCalls.push(name);if(!window.parent.connectionHostReady)throw Error('Host is not initialized yet');")
    return HTMLResponse(dashboard_html().replace("<head>", "<head>" + shim, 1))


@app.get("/test-mode-launch")
def test_mode_launch():
    return FileResponse(HERE / "mode_launch.html")


@app.post("/test-mode-launch-record")
async def test_mode_launch_record(request: Request):
    result = await request.json()
    result["environment"] = "In-app browser, simulated legacy host, real authenticated MCP, disposable saves; not native ChatGPT"
    (HERE.parent / "test-results/mode-launch-browser.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return {"saved": True}


@app.get("/test-approvals")
def test_approvals():
    return FileResponse(HERE / "approvals.html")


@app.get("/test-continuity")
def test_continuity():
    return FileResponse(HERE / "continuity.html")


@app.post("/test-continuity-fixture")
def test_continuity_fixture():
    global CAMPAIGN_ID
    from app.chat_game import ChatGame
    run = str(time.time_ns())
    engine = INNER.state.engine
    game = ChatGame(engine)
    engine.set_view_preferences(OWNER, {"panels": ["character"], "details": [], "hud_hidden": False, "world_tab": "log"})
    state = game.create(OWNER, "Disposable continuity fixture", "create-" + run, True)
    CAMPAIGN_ID = state["id"]
    state = game.update(OWNER, state["id"], "draft-" + run, 1, "Prepared browser fixture", {
        "character": {"name": "Continuity Test Scribe", "class_name": "Test Scribe",
                      "story_summary": "A disposable test character keeps the unfinished repair in view. " * 25},
        "continuity": {"scene": "The test gate", "last_player_intent": "Inspect the gate",
                       "pending_decision": "Speak to the keeper or inspect the hinge?",
                       "unresolved_threads": ["The hinge still needs repair"],
                       "npc_commitments": ["The keeper will return at noon"]},
        "upsert": {"abilities": [{"id": "browser-fixture-ability", "name": "Fixture Survey",
            "activation": "Action", "group": "utility", "rarity": "COMMON", "mp_cost": 3,
            "simple": "Inspect a fixture.", "mechanics": "Display fixture only; not an acquired player power.",
            "upgrades": [{"id": "browser-fixture-upgrade", "name": "Recorded fixture upgrade",
                          "mechanics": "An integrated display fixture; no additional activation."}]}]}})["campaign"]
    state = game.update(OWNER, state["id"], "note-" + run, state["version"], "Recorded test outcome", {
        "continuity": {"last_action": "Inspected the hinge", "outcome": "The pin is bent"}})["campaign"]
    engine.propose_action(OWNER, state["id"], "confirm-" + run, state["version"], "confirm_chat_character", {})
    return {"campaign": state}


@app.post("/test-continuity-record")
async def test_continuity_record(request: Request):
    result = await request.json()
    result["environment"] = "Local Chromium, simulated MCP Apps host, real authenticated transport, disposable SQLite campaigns; not ChatGPT"
    output = HERE.parent / "test-results/continuity-browser.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return {"saved": True}


@app.post("/test-expire-approval")
async def test_expire_approval(request: Request):
    from app import records
    body = await request.json()
    with INNER.state.engine.store.transaction() as db:
        records.update(db, "proposals_v1", {"id": body["proposal_id"], "owner": OWNER}, {"created_at": time.time() - 901})
    return {"expired": True}


@app.post("/test-approval-record")
async def test_approval_record(request: Request):
    result = await request.json()
    result["environment"] = "Local Chromium, simulated MCP Apps host and disposable campaigns; not ChatGPT"
    output = HERE.parent / "test-results/approvals.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return {"saved": True}


@app.post("/test-player-record")
async def test_player_record(request: Request):
    result = await request.json()
    result["environment"] = "Local Chromium, disposable renderer fixtures; not ChatGPT"
    output = HERE.parent / "test-results/player-view.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return {"saved": True}


@app.post("/test-rpc")
async def proxy(request: Request):
    if not AVAILABLE:
        return JSONResponse({"error": {"code": -32000, "message": "Connection unavailable (test fixture)"}}, status_code=503)
    body = await request.json()
    if (body.get("method") == "tools/call" and body.get("params", {}).get("name") in {"render_dashboard", "get_dashboard_update"}
            and not body["params"].get("arguments", {}).get("campaign_id")
            and body["params"].get("arguments", {}).get("game_id", "age-of-convergence") == "age-of-convergence"):
        body["params"]["arguments"] = {"campaign_id": CAMPAIGN_ID}
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=INNER),
                                base_url="http://127.0.0.1:8766") as client:
        response = await client.post("/mcp", json=body, headers={"Authorization": "Bearer " + TOKEN,
                                     "Accept": "application/json, text/event-stream"})
    return response.json()


@app.post("/test-availability")
async def test_availability(request: Request):
    global AVAILABLE
    AVAILABLE = (await request.json())["available"]
    return {"available": AVAILABLE}


@app.get("/test-state")
def test_state():
    engine = INNER.state.engine
    return {"campaign": engine.get_campaign(OWNER, CAMPAIGN_ID),
            "audit": engine.audit(OWNER, CAMPAIGN_ID),
            "preferences": engine.get_view_preferences(OWNER)}


@app.post("/test-proposal")
def test_proposal():
    engine = INNER.state.engine
    state = engine.get_campaign(OWNER, CAMPAIGN_ID)
    return engine.propose_action(OWNER, CAMPAIGN_ID, "browser-resume-001", state["version"], "resume", {})


@app.post("/test-record")
async def test_record(request: Request):
    result = await request.json()
    result["environment"] = "Simulated MCP Apps host in Chromium; disposable test fixtures; not ChatGPT"
    result["verified_at_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    output = HERE.parent / "test-results/browser.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return {"saved": True}
