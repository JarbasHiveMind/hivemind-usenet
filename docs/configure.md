# Configure the server side
<!-- agent-hint
covers: the server.json block of the wormhole and the start of the bridge
source: hivemind_usenet/wormhole.py, hivemind_usenet/bridge.py
generated: no
verify: python3 -c "import re,json,sys;s=open('hivemind_usenet/wormhole.py').read();[sys.exit(k) for b in re.findall(r'\x60{3}json\n(.*?)\x60{3}',open('docs/configure.md').read(),re.S) for k in json.loads(b)['network_protocol']['hivemind-usenet-wormhole'] if not (chr(34)+k+chr(34) in s)]"
see: connect.md
-->

This page shows the two server surfaces: the wormhole plugin of hivemind-core, and the bridge.

**This transport does not carry a HiveMind session.** With hivemind-core 5.4.1a1 and hivemind-bus-client 1.3.4a1, the satellite handshake never completes and the server cannot send ([issue 19](https://github.com/JarbasHiveMind/hivemind-usenet/issues/19)). The bridge answers each question with an error text ([issue 20](https://github.com/JarbasHiveMind/hivemind-usenet/issues/20)).

## Wormhole in hivemind-core

The wormhole links the server to one peer. The file is `~/.config/hivemind-core/server.json`.

```json
{
  "network_protocol": {
    "hivemind-usenet-wormhole": {
      "my_secret": "to-server-passphrase",
      "peer_secret": "to-satellite-passphrase",
      "server_url": "paganini.bofh.team",
      "group": "alt.anonymous.messages",
      "peer_pubkey": "-----BEGIN PGP PUBLIC KEY BLOCK-----\n...\n-----END PGP PUBLIC KEY BLOCK-----\n",
      "key_path": "/var/lib/hivemind/usenet-server.asc",
      "poll_seconds": 60
    }
  }
}
```

`my_secret` is the passphrase that the server reads with. `peer_secret` is the passphrase that it sends with. The other node has the two in reverse. Start the server with `hivemind-core listen`. To keep the WebSocket transport, leave its `hivemind-websocket-plugin` key in the block.

The `hivemind-usenet-wormhole` command runs the wormhole without hivemind-core. It drops each message that it receives, so use the plugin.

## Bridge

The bridge is a client of hivemind-core. It connects over the WebSocket transport.

Add its client on the server:

```bash
hivemind-core add-client --name usenet-bridge --access-key my-key \
    --password 'correct-horse-battery-staple-42' --allow recognizer_loop:utterance
```

The bridge pins the server key in the shared identity file. It does not create that file. Make it first:

```bash
hivemind-client --shared set-identity --key my-key \
    --password 'correct-horse-battery-staple-42' --host 127.0.0.1 --port 5678
```

```bash
hivemind-usenet-bridge \
    --my-secret 'bridge-code-word' --key-path bridge.asc \
    --reply-secret 'reply-code-word' --reply-pubkey asker.asc \
    --hive-host 127.0.0.1 --hive-key my-key --hive-password 'correct-horse-battery-staple-42'
```

The bridge reads articles under the code word and posts a reply. Give it `--key-path` and `--reply-pubkey`, so that the reply is encrypted. Without `--reply-pubkey`, the bridge posts the reply in clear text with the value of `--reply-secret` as the subject.

---
[Home](index.md) · [Connect a client →](connect.md)
