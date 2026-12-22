# Reference
<!-- agent-hint
covers: each configuration key, command flag, the frame format and the tests
source: hivemind_usenet/
generated: no
verify: python3 -c "import re,glob,sys;s=''.join(open(f).read() for f in glob.glob('hivemind_usenet/*.py'));[sys.exit(k) for k in re.findall(r'(--[a-z][a-z-]+)',''.join(l for l in open('docs/reference.md') if l.startswith(chr(124)+' \x60hivemind-'))) if chr(34)+k+chr(34) not in s]"
see: index.md
-->

This page lists the settings, the commands and the frame format.

## Wormhole keys

| Key | Default | Effect |
| :--- | :--- | :--- |
| `my_secret` | required | Passphrase that the node reads with. |
| `peer_secret` | required | Passphrase that the node sends with. |
| `peer_pubkey` | required | PGP public key of the peer, as text. |
| `peer_id` | `usenet-peer` | Access key that the connection carries. |
| `key_path` | `/tmp/hivemind_usenet_wormhole.asc` | PGP private key. Made when missing. |
| `server_url` | `paganini.bofh.team` | NNTP server, no login. |
| `group` | `alt.anonymous.messages` | Newsgroup. |
| `poll_seconds` | `30` | Poll interval. |
| `poll_limit` | `200` | Articles from one poll. |

## Client keys

The client takes `my_secret`, `hub_secret`, `hub_pubkey`, `key_path`, `server_url`, `group`, `poll_seconds` (30) and `poll_limit` (200). A keyword argument of the constructor has priority over the `config` dictionary.

## Commands

| Command | Flags |
| :--- | :--- |
| `hivemind-usenet-wormhole` | `--config --my-secret --peer-secret --peer-pubkey --key-path --server-url --group --poll-seconds` |
| `hivemind-usenet-client` | `--config --my-secret --hub-secret --hub-pubkey --key-path --server-url --group --poll-seconds` |
| `hivemind-usenet-bridge` | `--my-secret` (required), `--reply-secret --reply-pubkey --key-path --server-url --group --hive-host --hive-port --hive-key --hive-password --poll-seconds` |

## Frame format

The carrier cuts a message into parts of 6000 bytes. Each part is one article with this JSON, encrypted with PGP:

| Field | Content |
| :--- | :--- |
| `v` | carrier version, `1` |
| `mid` | message id, shared by the parts |
| `seq`, `n` | part number from 0, and number of parts |
| `kind` | `hive` for HiveMind messages, `nl` for text |
| `data` | the part, in base64 |

The receiver drops a repeated `(mid, seq)` pair and joins the message when all parts are there.

## Tests

```bash
uv venv --python 3.12
uv pip install --prerelease=allow -e ".[test]"
uv run pytest tests/
```

The tests replace the news server with a stub and use no network. The tests in `tests/e2e/` run a real server and client protocol over the real carrier. They do not use `UsenetWormhole`. The scripts in `examples/` need a live news server.

---
[← Security](security.md) · [Home](index.md)
