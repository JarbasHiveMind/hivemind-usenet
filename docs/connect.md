# Connect a client
<!-- agent-hint
covers: how the satellite client is built and what it needs from the server
source: hivemind_usenet/client.py
generated: no
verify: grep -q 'class HiveMindUsenetClient' hivemind_usenet/client.py && python3 -c "import re;s=open('hivemind_usenet/client.py').read();t=open('docs/connect.md').read();b=re.findall(r'\x60{3}python\n(.*?)\x60{3}',t,re.S)[0];compile(b,'page','exec');assert all(k+':' in s for k in re.findall(r'^    (\w+)=',b,re.M))"
see: security.md
-->

This page shows the key exchange and the satellite client.

**This transport does not carry a HiveMind session.** With hivemind-core 5, the satellite handshake never completes and the server cannot send ([issue 19](https://github.com/JarbasHiveMind/hivemind-usenet/issues/19)). The bridge answers each question with an error text ([issue 20](https://github.com/JarbasHiveMind/hivemind-usenet/issues/20)).

## Exchange keys first

The two nodes agree on two passphrases, one for each direction, and exchange their PGP public keys by another channel. There is no key exchange inside the transport. The satellite and the server each make a key with the command of the [README](../README.md#quickstart). In the commands, replace `node.asc` with the key path of the node: `satellite.asc` for the client below, and the [`key_path`](configure.md) of the server for the server.

## The client

```python
from hivemind_usenet.client import HiveMindUsenetClient

client = HiveMindUsenetClient(
    my_secret="to-satellite-passphrase",
    hub_secret="to-server-passphrase",
    hub_pubkey=open("server.asc").read(),
    server_url="paganini.bofh.team",
    key_path="satellite.asc",
)
client.connect()
client.start()
print(client.wait_for_handshake(timeout=600))
client.close()
```

`server.asc` holds the public key that the server operator gives you. It is not the key file of the server.

The names `hub_secret` and `hub_pubkey` are identifiers in the code. They mean the passphrase and the key of the server.

The example passes no access key and no password. The client reads its HiveMind identity from `~/.config/hivemind/usenet-client/`. When that folder has no identity file and the shared `~/.config/hivemind/_identity.json` exists, the client reads the shared file. The handshake takes the password from this identity. The server does not use the access key of the identity: the wormhole sets it from `peer_id`.

The `print` line shows `False` after 600 seconds ([issue 19](https://github.com/JarbasHiveMind/hivemind-usenet/issues/19)). The wormhole does not call `handle_new_client` of hivemind-core, so the server sends no handshake offer. The client waits for that offer and posts nothing.

The package also has a `hivemind-usenet-client` command. It connects and polls until you stop it. It has no flag to send a message. The [reference](reference.md#commands) lists its flags.

---
[← Configure](configure.md) · [Home](index.md) · [Security →](security.md)
