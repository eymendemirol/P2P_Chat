# P2P Chat over Tailscale

A small desktop chat app that connects two computers **directly**, with no central server, inside a private [Tailscale](https://tailscale.com/) network.

Tailscale gives every device a stable private IP (`100.x.x.x`) and encrypts all traffic with WireGuard. The app connects straight to the other person's Tailscale IP, so messages never pass through a server that could log them.

## Features

- Text chat between two peers over TCP
- File transfer
- Voice over UDP (PyAudio)
- Simple Tkinter interface

## How it works

1. Both people are logged into the same Tailscale network.
2. One side listens on its Tailscale IP (TCP port 5050, UDP 5051 for voice).
3. The other side connects to that IP.
4. Tailscale handles NAT traversal and encryption, so no ports need to be opened on the router.

**Security note:** the app does not add its own encryption. Confidentiality comes from Tailscale's WireGuard tunnel, so it should only be used inside a tailnet, never over the open internet.

## Run it

**Windows:** download `P2PChat.exe` from the [Releases](../../releases) page.

**From source:**

```bash
pip install -r P2P_Chat/requirements.txt
python P2P_Chat/p2p_chat.py
```

Find your Tailscale IP with `tailscale ip -4` and share it with the other person.

## Tech

Python · sockets (TCP/UDP) · threading · Tkinter · PyAudio · Tailscale

*An early learning project about networking and peer-to-peer connections.*
