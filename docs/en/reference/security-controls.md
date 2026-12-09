# Reference: security controls

| Control | How | Status |
|---|---|---|
| Network | Gateway and services only on `127.0.0.1`. PostgreSQL with no published ports | Verified with `ss -tlnp` (2026-11-24) |
| Secrets | `infrastructure/.env` in mode 600, ignored by git | Verified |
| Kilo CLI telemetry | `KILO_TELEMETRY_LEVEL=off` in `kilo.sh`, `openTelemetry: false`, `share: disabled`, `snapshot: false`, `autoupdate: false`, `kilo` provider disabled | Measured with a proxy that denied everything except the gateway: zero external connections **from the CLI** |
| VS Code extension telemetry | — | **Not verified** |
| Kilo key budget | `setup.sh` sets 10 USD | Applied in new installations. In the original installation it was not set |
| Global bash | `ask` in `config/kilo.example.json` | Applied in the example |
| Kilo sandbox | — | **Not tested** |

## Known limits

- With global bash set to `allow`, the `deny` rules on `.env` block the read tool and `cat`, but **not interpreters**: we checked that Python can read a `.env`.
- An `ask` rule on `git push` does not protect if bash is set to `allow`.

To report a vulnerability, see [`SECURITY.md`](../../../SECURITY.md).
