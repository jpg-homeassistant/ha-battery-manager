# Isolated Home Assistant validation

Use a separate clone at the commit under test and a dedicated Docker Engine or disposable VM. Obtain explicit authorization before running commands, downloading images, starting or stopping containers, or creating test users. Docker Engine and the Compose v2 plugin, Git, an available loopback port, and a browser are prerequisites. Confirm the Docker context points at the authorized isolated engine. The procedure assumes a Bash-compatible shell. The Compose file uses Home Assistant Container 2026.12.0 with a fresh project volume, a read-only test configuration and integration source, an internal network and port 18123 on IPv4 loopback. It does not mount host devices, a Docker socket, or any production directories. Image pulling uses the Docker host's network. Budget 5 GB of disk and 2 GB of RAM for Home Assistant, plus browser and host overhead. Compose caps the container at 2 CPUs and 2 GB. These estimates are not measurements.

From the isolated clone root, after authorization:

```sh
git status --short --branch
git rev-parse HEAD
docker context show
docker version
docker compose version
docker compose -f environments/testing/compose.yaml config
docker compose -f environments/testing/compose.yaml pull
docker image inspect ghcr.io/home-assistant/home-assistant:2026.12.0 --format '{{.Os}}/{{.Architecture}} {{json .RepoDigests}}'
docker compose -f environments/testing/compose.yaml up -d --pull never
docker compose -f environments/testing/compose.yaml ps
docker compose -f environments/testing/compose.yaml logs --tail=100 homeassistant
```

Check the rendered bindings and volume names before running pull or up. The service should be reachable at http://127.0.0.1:18123/ from that host. Remote browsers may need an authorized local tunnel. Keep the port local. Create fresh test credentials through onboarding and avoid any cloud account or production credential. In Settings, add Device Battery Manager and open the Batteries panel. Demo supplies independent registered devices with percentage readings. The test helpers and template entities provide controlled orphan percentage and binary readings. Test device-attached association editing with the Demo devices; use the in-memory regression for the mixed same-device and restricted-entity cases until equivalent isolated fixture data is available. Stock non-admin users can read entities by default, so an ordinary non-admin account only establishes write denial and does not prove a restricted entity policy. Use separate approved fixture evidence for read restrictions if the test UI cannot express them.

| Area | Evidence to collect |
| --- | --- |
| Setup and discovery | Install, open the route, check Demo device readings, change the test percentage through 0, 5, 20, and 60, toggle the binary source, and exercise the unknown and online switches. Record the reported state and the set's completeness. |
| Configuration and lifecycle | Rename and remove a test source, move a Demo device to a different area, assign a tracked source, restart and verify persistence, unload and reload, check panel removal and return. |
| Security and live updates | Compare administrator and non-admin access, verify restricted reads against a known test policy, change only a hidden source, and confirm the visible counts and updates are unchanged. Disconnect and reconnect with the panel open. Inspect WebSocket subscribe and unsubscribe frames for duplicates and verify controls recover. |
| Multiple pages | Use a test inventory exceeding 100 rows for the browser case, or record the authenticated Core fixture with a limit of 2 as separate partial evidence. Compare both sort directions, match a later-page name, check low-only and total, and confirm changing criteria resets the page. |
| Visual and accessibility | Capture cards, table, filters and details at desktop and mobile widths in both themes. Check keyboard focus, Escape and focus return, screen-reader names and live status, contrast, zoom and reflow at 320 CSS px, English and Spanish, and RTL with a supported user locale. Check the shared title after a different system language and integration reload. |
| Resources | Record idle and update CPU/RAM samples, architecture, digest, commit, OS and browser, results, unexpected behavior and sanitized logs. |

For runtime evidence and cleanup, run from the same directory only with the relevant authorization:

```sh
docker compose -f environments/testing/compose.yaml exec -T homeassistant python -m homeassistant --version
docker compose -f environments/testing/compose.yaml exec -T homeassistant python --version
docker compose -f environments/testing/compose.yaml restart homeassistant
docker compose -f environments/testing/compose.yaml stats --no-stream homeassistant
docker compose -f environments/testing/compose.yaml logs --tail=100 homeassistant
docker compose -f environments/testing/compose.yaml down
```

`down` retains `battery-manager-test_ha_test_config` with demo accounts and local assignments. Reuse it for recovery by starting the same project again. Delete only the named test volume under separate destructive authorization. The image remains in the engine cache and may be shared. Return the command results and sanitized visual evidence without credentials, tokens or unrelated records.

## Automated evidence and known Core warnings

GitHub Actions already exercises authenticated WebSocket requests, registry changes, reload, assignment persistence, and pagination/security using Core 2026.12.0 in memory. CI also rebuilds and checks the shipped panel. It is not a recorded browser or Docker session.

In [run 47581989353](https://github.com/jpg-homeassistant/ha-battery-manager/actions/runs/47581989353), six `NotAppKeyWarning` occurrences are emitted by Core's compatibility application assignment in [HTTP server](https://github.com/home-assistant/core/blob/2026.12.0/homeassistant/components/http/server.py#L393). The authenticated test adds one from the supervisor socket flag in [HTTP constants](https://github.com/home-assistant/core/blob/2026.12.0/homeassistant/components/http/const.py#L94) and one from authenticated request state in [HTTP auth](https://github.com/home-assistant/core/blob/2026.12.0/homeassistant/components/http/auth.py#L250). These locations are Core code reached via the official fixtures and HTTP middleware. No integration site produced any of the eight warnings. Leave them visible and recheck when updating Core.
