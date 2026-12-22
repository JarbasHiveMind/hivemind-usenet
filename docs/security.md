# Security
<!-- agent-hint
covers: what protects a message and what the transport cannot do
source: hivemind_usenet/carrier.py, hivemind_usenet/bridge.py
generated: no
verify: grep -q 'CHUNK_SIZE = 6_000' hivemind_usenet/carrier.py && grep -q '/tmp/hivemind_usenet' hivemind_usenet/wormhole.py && grep -q '/tmp/' docs/security.md
see: reference.md
-->

This page states what protects a message and where the transport stops.

**This transport does not carry a HiveMind session.** With hivemind-core 5.4.1a1 and hivemind-bus-client 1.3.4a1, the satellite handshake never completes and the server cannot send ([issue 19](https://github.com/JarbasHiveMind/hivemind-usenet/issues/19)). The bridge answers each question with an error text ([issue 20](https://github.com/JarbasHiveMind/hivemind-usenet/issues/20)).

## Layers

- **PGP.** Each frame is encrypted to the public key of the receiver.
- **hSub.** The subject is a salted hash of the passphrase. A reader without the passphrase cannot tell which messages are for you.

No HiveMind encryption is under these layers, because no session starts.

## Keys

The default key path is under `/tmp`, for example `/tmp/hivemind_usenet_wormhole.asc`. The private key has no passphrase, and the file is readable by other users under the usual umask. Set `key_path` to a private folder and run `chmod 600` on the file ([issue 22](https://github.com/JarbasHiveMind/hivemind-usenet/issues/22)).

## One direction that does pass

The wormhole gives its peer the key `usenet-peer`, or `peer_id`. If the server has a client with that access key, hivemind-core accepts the satellite bus messages that its rules allow. No password or handshake is checked, and no reply reaches the satellite. Do not create such a client.

## The bridge

A post under the code word becomes an utterance. All posters share one session, because the bridge gives no sender name. Anyone with the code word can ask. Without `--key-path` the bridge reads clear text, and a subject that equals the code word matches too.

## What this transport cannot do

- It does not complete a HiveMind handshake, so no Noise session protects a message.
- The server cannot send a message to the satellite.
- It does not sign frames. A message proves that the sender has the public key and the passphrase, not who the sender is.
- It does not resend a lost frame. A message with a missing frame never completes.
- It is slow: each node polls, and the default interval is 30 seconds (60 for the bridge).
- It does not use TLS. The NNTP connection is plain, so the network sees which server and group you use.
- It reads only the latest `poll_limit` articles (200) of the group. In a busy group, an article can pass between two polls.
- After one failed connection to the news server, the server object stays unused until a restart.
- It does not delete articles. They stay public as long as the server keeps them.

---
[← Connect a client](connect.md) · [Home](index.md) · [Reference →](reference.md)
