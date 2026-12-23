# hivemind-usenet documentation
<!-- agent-hint
covers: the reading order of the docs and one line for each page
source: docs/
generated: no
verify: diff <(ls docs/*.md | grep -v index.md | xargs -n1 basename | sort) <(grep -o '([a-z0-9-]*\.md)' docs/index.md | tr -d '()' | sort -u)
see: ../README.md
-->

Move HiveMind messages between two nodes through a Usenet newsgroup.

```mermaid
flowchart LR
    S[Satellite] -- "PGP frames" --> M[Newsgroup]
    M -- "PGP frames" --> C[hivemind-core]
```

**This transport does not carry a HiveMind session.** With hivemind-core 5, the satellite handshake never completes and the server cannot send ([issue 19](https://github.com/JarbasHiveMind/hivemind-usenet/issues/19)). The bridge answers each question with an error text ([issue 20](https://github.com/JarbasHiveMind/hivemind-usenet/issues/20)).

## Quickstart

```bash
uv venv --python 3.12
uv pip install --prerelease=allow hivemind-usenet
uv run python -c "from remailers.keys import Credentials; print(Credentials('node.asc').pubkey)"
```

The last command makes `node.asc` and prints the public key of this node. Run `chmod 600 node.asc`, because the file holds the private key.

## Pages

| Page | What you get there |
| :--- | :--- |
| [Configure](configure.md) | the server plugin in hivemind-core, and the bridge |
| [Connect a client](connect.md) | the satellite client and the key exchange |
| [Security](security.md) | what protects a message, and what the transport cannot do |
| [Reference](reference.md) | each option, key and the frame format |
