# Configure the server side
<!-- agent-hint
covers: the server.json block of the wormhole and the start of the bridge
source: hivemind_usenet/wormhole.py, hivemind_usenet/bridge.py
generated: no
verify: python3 -c "import re,json,sys;s=open('hivemind_usenet/wormhole.py').read();[sys.exit(k) for b in re.findall(r'\x60{3}json\n(.*?)\x60{3}',open('docs/configure.md').read(),re.S) for k in json.loads(b)['network_protocol']['hivemind-usenet-wormhole'] if not (chr(34)+k+chr(34) in s)]"
see: connect.md
-->

This page shows how to set up the wormhole plugin of hivemind-core, and the bridge.

**This transport does not carry a HiveMind session.** With hivemind-core 5, the satellite handshake never completes and the server cannot send ([issue 19](https://github.com/JarbasHiveMind/hivemind-usenet/issues/19)). The bridge answers each question with an error text ([issue 20](https://github.com/JarbasHiveMind/hivemind-usenet/issues/20)).

## Wormhole in hivemind-core

The wormhole links the server to one peer. Install the package into the environment of hivemind-core, with Python 3.11 or 3.12:

```bash
uv pip install --prerelease=allow hivemind-usenet
```

The plugin name is `hivemind-usenet-wormhole`, in the entry-point group `hivemind.network.protocol`. Enable it in `~/.config/hivemind-core/server.json`:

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

The wormhole makes its PGP key at `key_path` when the file is missing. The folder must exist. To give the public key to the other node before the first start, run the command of the [README](../README.md#quickstart) with the path of `key_path`.

The default news server is `paganini.bofh.team`, and `news.tcpreset.net` is a second one. The server list of the `usenet` package records that both accept posts to test groups with no account. Set `server_url` to change the server.

The `hivemind-usenet-wormhole` command runs the wormhole without hivemind-core. It drops each message that it receives, so use the plugin.

## Bridge

The bridge is a client of hivemind-core. It connects over the WebSocket transport.

Add its client on the server:

```bash
hivemind-core add-client --name usenet-bridge --access-key my-key \
    --password 'correct-horse-battery-staple-42' --allow recognizer_loop:utterance
```

The bridge keeps its HiveMind identity and the pinned server key in `~/.config/hivemind/usenet-bridge/`. When that folder has no identity file and the shared `~/.config/hivemind/_identity.json` exists, the bridge uses the shared file. The flags below give the bridge its server address, access key and password.

Start the bridge:

```bash
hivemind-usenet-bridge \
    --my-secret 'bridge-code-word' --key-path bridge.asc \
    --reply-secret 'reply-code-word' --reply-pubkey asker.asc \
    --hive-host 127.0.0.1 --hive-key my-key --hive-password 'correct-horse-battery-staple-42'
```

`--my-secret` is the code word of the questions. `asker.asc` holds the public key of the person who asks. That person needs the public key of the bridge. To make `bridge.asc` and to print its public key, run the commands of the [README](../README.md#quickstart) with `bridge.asc` in place of `node.asc`.

Start hivemind-core first. The bridge posts no reply while it waits for its first connection to the server.

With `--key-path`, the bridge handles only the posts that hold a carrier frame of kind `nl` in a PGP message. Without `--key-path`, it reads clear text. The package has no command that posts a question. A program posts one with `UsenetCarrier.send` and `kind="nl"`.

Give the bridge `--key-path` and `--reply-pubkey`, so that the reply is encrypted. Without one of the two, the bridge posts the reply in clear text. The subject is then the value of `--reply-secret`, or `hivemind-reply` when you give none.

---
[Home](index.md) · [Connect a client →](connect.md)
