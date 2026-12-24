# Security
<!-- agent-hint
covers: what protects a message and what the transport cannot do
source: hivemind_usenet/carrier.py, hivemind_usenet/bridge.py, hivemind_usenet/wormhole.py, hivemind_usenet/client.py
generated: no
verify: for n in wormhole client; do grep -q "/tmp/hivemind_usenet_$n.asc" hivemind_usenet/$n.py && tail -n +9 docs/security.md | grep -q "/tmp/hivemind_usenet_$n.asc" || exit 1; done
see: reference.md
-->

This page states what protects a message and where the transport stops.

**This transport does not carry a HiveMind session.** With hivemind-core 5, the satellite handshake never completes and the server cannot send ([issue 19](https://github.com/JarbasHiveMind/hivemind-usenet/issues/19)). The bridge answers each question with an error text ([issue 20](https://github.com/JarbasHiveMind/hivemind-usenet/issues/20)).

## Layers

- **PGP.** The carrier encrypts each frame to the public key of the receiver. The PGP message names the key ID of the receiver, so a reader can group the articles of one receiver.
- **hSub.** The subject of a carrier frame is a salted hash of the passphrase, so it does not show the passphrase. A reader can test a guess against it. Use a long passphrase.

No HiveMind encryption protects a message, because no session starts.

## Keys

The default key paths are `/tmp/hivemind_usenet_wormhole.asc` for the wormhole and `/tmp/hivemind_usenet_client.asc` for the client. The private key has no passphrase. With umask 022, other users of the machine can read the file. Set `key_path` to a private folder and run `chmod 600` on the file ([issue 22](https://github.com/JarbasHiveMind/hivemind-usenet/issues/22)).

## The peer access key

Do not add a client to the server with the access key `usenet-peer`, or with the value of `peer_id`. The wormhole does not run the HiveMind handshake.

## The bridge

The bridge treats each post under the code word as a question. It sends no utterance to the server, because its request fails ([issue 20](https://github.com/JarbasHiveMind/hivemind-usenet/issues/20)). All posters share one session, because the bridge gives no sender name.

With `--key-path`, the bridge reads PGP messages. Do not rely on the code word or on the public key of the bridge to limit who can ask. Without `--key-path`, the code word is enough. The bridge then reads clear text, and a subject that equals the code word matches too. In this mode the bridge keeps no list of the posts that it handled. It handles the same post again at each poll, while the post is among the latest 200 articles.

Without `--key-path` or without `--reply-pubkey`, the bridge posts its reply in clear text. The subject is then the value of `--reply-secret` itself, or `hivemind-reply` when you give none ([issue 20](https://github.com/JarbasHiveMind/hivemind-usenet/issues/20)). Give the bridge `--key-path` and `--reply-pubkey`.

With or without `--key-path`, a post does not prove that its sender knows the code word.

## What this transport cannot do

- It does not complete a HiveMind handshake, so no Noise session protects a message.
- The server cannot send a message to the satellite.
- It does not sign frames. A message does not prove who the sender is, and it does not prove that the sender knows the passphrase.
- It does not resend a lost frame. A message with a missing frame never completes.
- It keeps the list of received frames in memory only. After a restart, the carrier reads the matching frames in the poll window again.
- It is slow: each node polls, and the default interval is 30 seconds (60 for the bridge).
- It does not use TLS. The NNTP connection is plain, so the network sees which server and group you use.
- It reads only the latest `poll_limit` articles (200) of the group. In a busy group, an article can pass between two polls.
- After one failed connection to the news server, the server object stays unused until a restart.
- It does not delete articles. They stay public as long as the server keeps them.

---
[← Connect a client](connect.md) · [Home](index.md) · [Reference →](reference.md)
