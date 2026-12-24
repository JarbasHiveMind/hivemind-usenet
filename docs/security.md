# Security model

hivemind-usenet stacks two independent crypto layers. Understanding the split is
the key to reasoning about what is protected and against whom.

```
┌─ HiveMind session (end-to-end) ─────────────────────────────┐
│  HELLO / HANDSHAKE  →  AES-GCM (or ChaCha20-Poly1305) session│
│  the same handshake the WebSocket transport uses, unchanged  │
└──────────────────────────────────────────────────────────────┘
                          ▲ rides on top of ▼
┌─ Usenet carrier (transport, per article) ───────────────────┐
│  PGP encryption to the peer's public key                     │
│  hSub addressing (hashed subject, shared passphrase)         │
└──────────────────────────────────────────────────────────────┘
                          ▲ posted to ▼
                   alt.anonymous.messages
```

## Layer 1: Usenet carrier (transport)

The carrier is the analogue of TLS for a WebSocket. Each article is:

- **Encrypted with PGP** to the recipient's RSA public key (through
  `remailers.keys.Credentials`, RSA-4096 by default). Only the holder of the
  matching private key can decrypt it.
- **Addressed with hSub**: the subject line is `create_hsub(peer_secret)`, a
  hash of a shared passphrase. A receiver keeps only articles where
  `match_hsub(subject, my_secret)` is true. The recipient stays *unlinkable*.
  To any third party the subject is opaque, and only a holder of the secret
  can tell which articles are theirs.

hSub is **symmetric shared-secret**: both peers must agree on the passphrase
and exchange PGP public keys out of band before the first post. There is no
in-band key exchange in v1.

## Layer 2: HiveMind session (end-to-end)

The HiveMind handshake and AES session key negotiation ride on top of the
carrier *unchanged* from the WebSocket transport. HELLO and HANDSHAKE are
ordinary `HiveMessage`s, serialized, chunked, PGP-encrypted, and posted like
any other payload. Once the handshake completes, hivemind-core AES-encrypts
every bus message **before** it reaches the carrier. So even an attacker who
defeats the PGP layer, or a future bug in it, still faces the HiveMind session
cipher.

The `test_payload_is_encrypted_on_the_wire` end-to-end test asserts exactly
this. A known plaintext marker placed in a bus utterance never appears in any
article held by the (faked) news server.

## Threat model: what each layer buys you

| Adversary | Mitigation |
|-----------|------------|
| Passive newsgroup reader | PGP hides content. hSub hides the recipient. |
| News server operator | The same protection applies: the operator sees opaque ciphertext under opaque subjects. |
| Defeats or strips the PGP layer | The HiveMind AES session still protects bus payloads. |
| Wants to inject a forged bus message | The HiveMind handshake authenticates the session. ACLs (`allowed_types`) gate what a satellite may inject. |
| Network-level observer of your IP | You only ever talk to a public news server, with no direct peer connection, no shared IP, and no registered account on anon-post servers. |

What it does **not** give you: low latency, delivery guarantees, or resistance
to traffic analysis of *volume and timing* on the newsgroup. Treat it as a
covert, control-plane, or fallback link.

## The key of a node

Each node has a private PGP key. The wormhole and the client make the key at the first start, when the file is missing.

| Program | Default file |
| --- | --- |
| `hivemind-usenet-wormhole` | `~/.local/share/hivemind/hivemind_usenet_wormhole.asc` |
| `hivemind-usenet-client` | `~/.local/share/hivemind/hivemind_usenet_client.asc` |
| `hivemind-usenet-bridge` | none: the bridge has a key only with `--key-path` |

When `XDG_DATA_HOME` is set, it replaces `~/.local/share`. `--key-path`, or `key_path` in a config file, selects another file. Give the full path, without `~`, in an existing safe folder. A folder is safe when only the account of the node and root can write to it and to each folder above it. The node does not check the folder.

The account of the node needs a home folder that it can write to. If it has none, set `HOME` to a safe folder that it can write to: `XDG_DATA_HOME` or `--key-path` alone is not sufficient.

In a container, keep the key on a volume, also when the container runs as root. Set `HOME` to a folder on the volume: the identity file of the client is then on the volume too. If you select a file on the volume with `--key-path`, `HOME` must still be a safe folder that the account can write to. A new volume belongs to root: when the container runs as another account, first make that account the owner of the folder. Without a volume, the key is lost with the container, and the peer needs the new public key.

To move a node into a container, stop the node and copy its key file to the path that the node uses there. Make the missing folders first. The account of the container must be the owner of the copy and of each folder that you made. Without the copy, the node makes a new key. For the client, also copy the folder `~/.config/hivemind` to the same place below the new `HOME`: it holds the access key and the password of the client. The account of the container must be the owner of this copy too.

The key has no passphrase. A new file has mode 0600: only its owner can read it. At log level `INFO`, the log gives the path of the new file. A node never changes the mode of an existing file. When other accounts can use the file, the node starts and logs a warning.

If another account could read the key, or the folder of the file is not safe, replace the key as shown below. If not, make the account of the node the owner of the file, then run `chmod 600` on it. In the opposite order, a node that reads the file through a group cannot start.

### Replace the key

1. Stop the node.
2. Select the folder for the new key. Keep the folder of the old file only when it is safe and the account of the node can write to it. If not, make a folder for this node with the command below.
3. Delete the old file, as root if necessary. If you made a folder, set `--key-path` to a file in it, for example `/var/lib/hivemind-usenet/node.asc`.
4. Start the node. It makes a new key.
5. Give the new public key to the peer.

After `-o`, write the account of the node in place of `hivemind`:

```bash
sudo install -d -m 700 -o hivemind /var/lib/hivemind-usenet
```

Make this folder in a safe place such as `/var/lib`. In a folder that other accounts can write to, they can put their own folder in its place. Never change the owner or the mode of a folder that other accounts or programs use, for example `/tmp` or `/etc`. The owner of a folder can delete each file in it.

### Give the public key to the peer

Run this command with the account of the node, in a safe folder, for example its home folder. For `/path/to/node.asc`, write the full path of the key file of the node: the default file, or the file of `--key-path`.

```bash
python -c "from pgpy import PGPKey; key = PGPKey.from_file('/path/to/node.asc')[0]; open('node_public.asc', 'w').write(str(key.pubkey))"
```

The command makes no key: when the file is missing, it stops with an error. The peer uses `node_public.asc` as `--peer-pubkey` when it is a wormhole, and as `--hub-pubkey` when it is a client. Never send the private key file. Before you send the public key, give the file a name that shows its node, for example `wormhole_public.asc`. A second `node_public.asc` replaces the first one.

Two new nodes need the public key of each other before the first start. On each node, make the key with one of these commands, then give the public key to the peer:

```bash
# the default file of the wormhole; for the client, write `client` for `wormhole`
python -c "from hivemind_usenet.keys import load_default_credentials as make; make('hivemind_usenet_wormhole.asc')"
# a file for `--key-path`
python -c "from hivemind_usenet.keys import load_credentials as make; make('/path/to/node.asc')"
```

Run them with the account of the node and with the same `HOME` and `XDG_DATA_HOME`, in the same folder as the command above. They keep a key that exists.

### A key in `/tmp`

This section is for a node without `--key-path`. If `--key-path` selects a file in `/tmp`, replace the key as shown above.

The node does not use a key file in `/tmp`, for example `/tmp/hivemind_usenet_wormhole.asc` or `/tmp/hivemind_usenet_client.asc`. Other accounts on the computer can read a file there, or put their own key at that path first. When the node has no key in the data directory, it logs a warning and makes a new key there.

1. Start the node. It makes the new key in the data directory.
2. Write the public key of the new file to `node_public.asc`, as shown above.
3. Give this file to the peer. Until the peer uses it, this node cannot read the messages of the peer.
4. Delete the file in `/tmp`, as root if necessary.

The public key of the peer stays the same.

## Python 3.12 ceiling: why

The package is capped at `requires-python = ">=3.10,<3.13"`, and the CI matrix
covers `3.10 / 3.11 / 3.12`.

The carrier's PGP crypto comes from `remailers`, which depends on **PGPy**.
PGPy imports the standard-library **`imghdr`** module, and `imghdr` was
**removed in Python 3.13** (PEP 594). On 3.13+ the import fails at load time,
so the whole carrier is unusable.

The cap is therefore a hard transitive constraint, not a policy choice.
Supporting 3.13+ would require migrating off PGPy, which is out of scope for
this repo. The `license_check` and `pip_audit` CI jobs are pinned to Python
3.12 and exclude the git-installed `usenet`, `remailers`, and self packages so
they stay green under the same ceiling.

---
[← Configuration](configuration.md) · [Home](index.md) · [Examples →](examples.md)
