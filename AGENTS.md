# AGENTS.md: hivemind-usenet

A HiveMind transport over a Usenet newsgroup: a carrier, a server plugin, a satellite client and a text bridge.

## Map

| Path | Content |
| :--- | :--- |
| `hivemind_usenet/carrier.py` | chunks, PGP, hSub subjects, reassembly |
| `hivemind_usenet/wormhole.py` | the `NetworkProtocol` plugin `hivemind-usenet-wormhole` |
| `hivemind_usenet/client.py` | the satellite client |
| `hivemind_usenet/bridge.py` | the text bridge |
| `tests/` | offline tests with a stub network |
| `docs/` | user pages, start at `docs/index.md` |

## Setup and test

```bash
uv venv --python 3.12
uv pip install --prerelease=allow -e ".[test]"
uv run pytest tests/
```

## Rules

- Keep the Python cap `<3.13`. PGPy imports `imghdr`, which Python 3.13 removed.
- `my_secret` is the passphrase a node reads with, `peer_secret` or `hub_secret` the one it sends with. A rename can swap the directions.
- The bridge sends the server answer unchanged; its error text is the only text of its own.
- No test may use the network.
