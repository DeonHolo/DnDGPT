# Dashboard updates without repeated cards

Runtime 1.4.2 addresses a different failure from the 1.4.1 initialization repair: a mounted side panel can remain on an older campaign version when a chat save is not delivered to that UI instance. Opening another dashboard card and expanding it appeared to fix the display because it created or supplied a refreshed instance. A successful save verifies storage, not delivery to every existing panel.

## Change

The mounted view now calls the app-only, read-only `get_dashboard_update` tool independently of model responses. It checks the selected campaign about every five to six seconds while visible, immediately on focus/visibility restoration and through the existing Refresh control. With no campaign selected it refreshes the chooser/list less frequently. Failures back off to at most 45 seconds and retry without opening another card.

The server returns an unchanged-version acknowledgment without a full campaign, or the latest authoritative snapshot in UI-only metadata. Pending reviews are checked even when the campaign version is unchanged. Reads remain owner-authorized, mode-specific and free of gameplay mutations, dice or clock advancement. A missing selection never chooses another save implicitly.

Neither timer refresh nor dashboard game/save selection calls `render_dashboard`. That tool remains the explicit opening/reopening entrypoint. These UI reads do not ask the GM for another answer. No independent model service or API key is involved. This is not a promise about OpenAI's future metering policies.

Selection epochs discard old responses after game or campaign changes. Unchanged polls leave the current DOM intact. Saved snapshots also add/update their own save-list entry, so an arriving creation/rename result is immediately selectable.

## Evidence

Before the change, a real authenticated local MCP save from the test host, deliberately not forwarded to the mounted view, failed to appear within the eight-second observation window. The old fallback waited 45 seconds. Previous tests covered a forwarded notification and an explicit `refresh()` call; neither established timely independent side-panel updates.

`dndgpt-app/tests/test_dashboard_sync.py` covers conditional reads in all three modes, private snapshots, no reopening metadata, owner/mode isolation, mode-neutral listing, read-only access, unchanged-state pending reviews and absence of campaign mutation. `dndgpt-app/tests/host_connection.html` exercises actual browser bootstrap plus independent saves, standard and compatibility hosts, a narrow side panel, temporary failure recovery and a delayed response after selecting another save.

The focused Windows checks passed 30 cases, followed by all seven sync cases after adding the pending-review test. The in-app browser passed all 14 host/sync cases and six mode/layout cases. Rule-reference synchronization and `git diff --check` passed. The generated dashboard modules were rebuilt.

Local browser transport is a simulated host with real authenticated MCP and disposable SQLite saves; it is not evidence of an Android or native ChatGPT runtime by itself.

## Published verification

Implementation `683d816e1456a890ae755e348b1d50b8bee80396` passed all **814 tests**, hosted-runtime import checks, reference synchronization and portable packaging in both the [isolated candidate run](https://github.com/DeonHolo/DnDGPT/actions/runs/46826873690) and [main run](https://github.com/DeonHolo/DnDGPT/actions/runs/46827360065).

At 2026-12-02 06:49:56 UTC, the public service reported 1.4.2 and served the exact tested dashboard: 273,304 bytes, SHA-256 `7ce49e0622bff0866f3677b026957c1a3e9156a7980f91b584c0be39776b3432`. Protected endpoints still rejected anonymous access. The connected native `render_dashboard` tool returned app version 1.4.2 with the neutral mode chooser, without selecting or creating a campaign.

No production campaign was read, created, modified or converted. No ZIP, OAuth changes or new permissions were needed. The live ChatGPT panel was not visually verified: no expanded MCP App was available, and the in-chat browser did not reach ChatGPT's app. Native Android remains unverified. All 20 browser checks used the in-chat browser; future UI checks should use that browser only, per the user's preference.

Already mounted older HTML must be reopened once to receive the new JavaScript. Subsequent turns use in-place synchronization; this is not a request to open a card each turn.

## Chat/Work research, checked 2026-12-02

OpenAI's [usage transition notice](https://help.openai.com/en/articles/20001625-understanding-chatgpt-and-codex-usage-limits) says Plus, Pro and Business share a ChatGPT/Codex allowance starting in December; Instant chat is excluded. Usage is measured in tokens and depends on model and task. Rollout can differ between accounts.

The current [Intelligent UI help](https://help.openai.com/en/articles/20001598-intelligent-ui-in-chatgpt) still documents Intelligent UI in Chat, including Instant through Extra High, and excludes Work and Pro reasoning. It does not establish post-merger behavior. No unchanged-support or retirement promise was found during this check.

[Plugin Extensions](https://developers.openai.com/plugins/build/extensions) still documents conversation side panels through the thread entrypoint. These are the dashboard's integration, separate from model-generated Intelligent UI. Current support does not guarantee future behavior. DnDGPT's authoritative saves remain in its own storage.
