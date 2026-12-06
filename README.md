# Device Battery Manager

A local-first Home Assistant integration for centralized battery management.

**Status: development preview.** The integration includes UI setup, native battery discovery, and the Batteries panel with live updates and contextual source assignments. The offline Battery Notes catalog provides battery type and quantity with independent manual corrections. Manual inclusion and notifications remain planned for the first stable version. Home stock and replacement history are deferred beyond it. Home Assistant Marketplace is the intended distribution channel. The integration is not listed in its catalog.

Start with [AGENTS.md](AGENTS.md), [specification](docs/SPECIFICATION.md), [development guide](docs/DEVELOPMENT.md) and [repository bootstrap](docs/BOOTSTRAP.md).

See [compatibility evidence and badge status](docs/COMPATIBILITY.md#readme-indicators) for the current verification state.

## License and attribution

Created by Juan Pedro González Gutiérrez and released under the MIT License. See [LICENSE](LICENSE). If you reuse or build upon this project, we kindly ask you to credit the original author, Device Battery Manager and its contributors, and link to the original repository. Additional attribution is appreciated, not an additional licensing restriction. Preserve copyright and license notices as required by MIT.

We acknowledge Home Assistant, Battery Notes and the open-source projects listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## Development environment

Home Assistant OS and Home Assistant Container are supported targets. Docker or Rancher Desktop is recommended for isolated development tests. See [container development](docs/DEVELOPMENT.md#container-development). Isolated Container review has begun; final real-installation acceptance and HA OS verification remain pending. The panel ships as self-contained JavaScript so Node.js is needed only for development builds in CI.

For current evidence and onboarding, see [Status](docs/STATUS.md), [AGENTS.md](AGENTS.md) and [ADRs](docs/adr/README.md).

See [Battery queries and automation authorization](docs/AUTOMATIONS.md) for action examples and current execution limits.

Contributors can use the [portable validation commands and evidence guide](docs/VALIDATION_TOOLING.md).
