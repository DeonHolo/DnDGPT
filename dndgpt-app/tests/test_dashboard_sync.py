"""The mounted app reads its selected save independently of chat result delivery."""
import json

import pytest

from .test_server import rpc, tool


MODES = ("dnd-2024", "age-of-convergence", "sovereign-system")


@pytest.mark.parametrize("mode", MODES)
def test_selected_dashboard_update_is_conditional_and_authoritative(web, mode):
    state = tool(web, "create_chat_game", {"name": "Independent side panel", "action_id": "sync-create",
                 "disposable": True, "game_id": mode})["structuredContent"]["campaign"]
    args = {"campaign_id": state["id"], "game_id": mode}
    first = tool(web, "get_dashboard_update", args)
    assert not first.get("isError"), first
    assert first["structuredContent"]["version"] == state["version"]
    assert first["_meta"]["campaign_snapshot"] == state
    unchanged = tool(web, "get_dashboard_update", {**args, "known_version": state["version"]})
    assert unchanged["structuredContent"]["unchanged"] is True
    assert "campaign_snapshot" not in unchanged.get("_meta", {})
    assert "campaign" not in unchanged["structuredContent"]
    assert len(json.dumps(unchanged)) < 1200
    # A separate tool commits the next version. No render_dashboard or push is involved.
    updated = tool(web, "save_chat_update", {"campaign_id": state["id"], "action_id": "sync-update",
                   "expected_version": state["version"], "summary": "Independent commit",
                   "changes": {"current_location": "The moonlit ferry"}})["structuredContent"]["campaign"]
    fresh = tool(web, "get_dashboard_update", {**args, "known_version": state["version"]})
    assert fresh["structuredContent"]["unchanged"] is False
    assert fresh["_meta"]["campaign_snapshot"] == updated
    assert tool(web, "get_campaign", {"campaign_id": state["id"]})["structuredContent"]["campaign"] == updated


def test_dashboard_sync_is_app_only_and_cannot_mount_a_new_card(web):
    definition = next(t for t in rpc(web, "tools/list")["tools"] if t["name"] == "get_dashboard_update")
    assert definition["annotations"]["readOnlyHint"] is True
    assert definition["_meta"]["ui"]["visibility"] == ["app"]
    assert "resourceUri" not in definition["_meta"]["ui"]
    assert "openai/outputTemplate" not in definition["_meta"]
    assert "openai/ui" not in definition["_meta"]


def test_dashboard_sync_cannot_read_another_owner_or_mix_modes(web, tokens):
    state = tool(web, "create_chat_game", {"name": "Private side panel", "action_id": "sync-private",
                 "disposable": True, "game_id": MODES[2]})["structuredContent"]["campaign"]
    other = rpc(web, "tools/call", {"name": "get_dashboard_update", "arguments": {"campaign_id": state["id"]}},
                headers={"Authorization": "Bearer " + tokens(subject="other-reader")})
    assert other["isError"] and other["structuredContent"]["status"] == 404
    mixed = tool(web, "get_dashboard_update", {"campaign_id": state["id"], "game_id": MODES[0]})
    assert mixed["isError"] and mixed["structuredContent"]["error"] == "game_mismatch"


def test_neutral_sync_keeps_mode_choice_and_never_selects_a_save(web):
    for mode in MODES:
        tool(web, "create_chat_game", {"name": mode, "action_id": "sync-mode-"+mode,
             "disposable": True, "game_id": mode})
    neutral = tool(web, "get_dashboard_update")["structuredContent"]
    assert neutral["mode_selection_required"] is True
    assert neutral["game_id"] is None and neutral["campaign"] is None and neutral["campaigns"] == []
    selected = tool(web, "get_dashboard_update", {"game_id": MODES[1]})["structuredContent"]
    assert selected["game_id"] == MODES[1] and selected["campaign"] is None
    assert len(selected["campaigns"]) == 1
    assert selected["campaigns"][0]["game_id"] == MODES[1]


def test_sovereign_save_list_works_before_any_campaign_is_saved(web):
    args = {"game_id": "sovereign-system"}
    empty = tool(web, "get_dashboard_update", args)
    assert not empty.get("isError")
    assert empty["structuredContent"]["campaigns"] == []
    assert empty["structuredContent"]["campaign"] is None
    assert tool(web, "list_campaigns", args)["structuredContent"]["campaigns"] == []

    draft = tool(web, "create_chat_game", {
        **args, "name": "Disposable opening draft", "action_id": "sync-opening-draft", "disposable": True,
    })["structuredContent"]["campaign"]
    unselected = tool(web, "get_dashboard_update", args)
    assert not unselected.get("isError")
    assert unselected["structuredContent"]["campaign"] is None
    assert [row["id"] for row in unselected["structuredContent"]["campaigns"]] == [draft["id"]]
    assert tool(web, "list_campaigns", args)["structuredContent"]["campaigns"] == unselected["structuredContent"]["campaigns"]


def test_unchanged_campaign_still_refreshes_a_pending_review(web, tokens):
    state = web.post("/api/campaigns", json={"name": "Sync approval fixture", "action_id": "sync-sandbox"}).json()["campaign"]
    proposed = tool(web, "propose_action", {"campaign_id": state["id"], "action_id": "sync-review",
                    "expected_version": state["version"], "kind": "resume", "payload": {}})
    # Read-only credentials suffice; a new review need not increment the save version.
    result = rpc(web, "tools/call", {"name": "get_dashboard_update", "arguments": {
                 "campaign_id": state["id"], "known_version": state["version"]}},
                 headers={"Authorization": "Bearer " + tokens(scopes="campaign:read")})
    assert not result.get("isError"), result
    assert result["structuredContent"]["unchanged"] is True
    assert result["_meta"]["approval"]["proposal"] == proposed["structuredContent"]["proposal"]
    assert "campaign_snapshot" not in result["_meta"]
    assert tool(web, "get_campaign", {"campaign_id": state["id"]})["structuredContent"]["campaign"] == state
