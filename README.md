# hivemind-usenet
<!-- agent-hint
covers: what the package is, what works, and how to install it
source: pyproject.toml, hivemind_usenet/
generated: no
verify: grep -q 'requires-python = ">=3.10,<3.13"' pyproject.toml && sed '1,/-->/d' README.md | grep -q 'hivemind-usenet-wormhole' && grep -q 'hivemind-usenet-wormhole' pyproject.toml
see: docs/index.md
-->

A HiveMind transport over a Usenet newsgroup, for nodes with no direct network path. The package has a server plugin (`hivemind-usenet-wormhole`), a satellite client and a bridge for posts in natural language.

**This transport does not carry a HiveMind session.** With hivemind-core 5, the satellite handshake never completes and the server cannot send ([issue 19](https://github.com/JarbasHiveMind/hivemind-usenet/issues/19)). The bridge answers each question with an error text ([issue 20](https://github.com/JarbasHiveMind/hivemind-usenet/issues/20)).

## Install

```bash
uv venv --python 3.12
uv pip install --prerelease=allow hivemind-usenet
```

Use Python 3.11 or 3.12. The package accepts Python 3.10 to 3.12, and hivemind-core 5 needs 3.11 or later. Each release of the package is a prerelease, so keep `--prerelease=allow`.

## Quickstart

Each node needs a PGP key. This command makes `node.asc` and prints the public key to give to the other node:

```bash
uv run python -c "from remailers.keys import Credentials; print(Credentials('node.asc').pubkey)"
chmod 600 node.asc
```

The printed block starts with `-----BEGIN PGP PUBLIC KEY BLOCK-----`.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Configure](docs/configure.md) | the server plugin in hivemind-core, and the bridge |
| [Connect a client](docs/connect.md) | the satellite client and the key exchange |
| [Security](docs/security.md) | what protects a message, and what the transport cannot do |
| [Reference](docs/reference.md) | each option, key and the frame format |
| [HiveMind transports](https://jarbashivemind.github.io/HiveMind-community-docs/server/transports/) | the other HiveMind transports, in the community docs |

## License

Apache-2.0
