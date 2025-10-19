\# \[P2P_Chat\] - P2P Chat over Tailscale

A simple, secure, and serverless peer-to-peer chat application designed
to run exclusively on your private \[Tailscale\](https://tailscale.com/)
network.

\## Overview

This project provides a true P2P chat experience by leveraging the
zero-configuration networking and end-to-end encryption of Tailscale.
Instead of relying on a central server that can log messages or act as a
single point of failure, this application connects peers directly using
their stable Tailscale IP addresses.

All communication happens directly between your devices, secured by
WireGuard®, and is only accessible to an authenticated user within your
tailnet.

\## Features

\* \*\*Serverless P2P Architecture:\*\* No central server, no data
logging, no intermediaries. \* \*\*Secure by Default:\*\* All traffic is
automatically end-to-end encrypted by Tailscale\'s underlying
WireGuard®-based protocol. \* \*\*Zero-Config Networking:\*\* Runs on
your existing Tailscale network. No need to manage firewalls, open
ports, or deal with complex NAT traversal. \* \*\*Private &
Isolated:\*\* Only devices authenticated and present in your tailnet can
discover or connect to each other. \* \*\*Ready to Use:\*\* No
installation or building required. Just download the executable and run.
\* \*\*You can transfer files.

\## How It Works

1\. \*\*Tailscale Network:\*\* This application assumes all participants
are logged into the same Tailscale network (tailnet). 2. \*\*Stable
IPs:\*\* Each device on the tailnet has a stable, private IP address in
the \`100.x.x.x\` range. 3. \*\*P2P Connection:\*\* The application
binds to the host\'s Tailscale IP. To start a chat, you simply connect
directly to the Tailscale IP of your peer. 4. \*\*Tailscale Magic:\*\*
Tailscale handles all the complex networking (NAT traversal, encryption,
and key exchange), providing a secure and stable connection as if the
devices were on the same local network.

\## Prerequisites

Before you begin, ensure you have the following installed on all
participating machines:

1\. \*\*Tailscale:\*\* You must have a Tailscale account, and Tailscale
must be installed and running. \* \[Download
Tailscale\](https://tailscale.com/download) \* Run \`tailscale up\` to
connect. 2. \*\*Windows OS:\*\* This application is provided as a
Windows executable (\`.exe\`).

\## Installation

You don\'t need to build this project from source. You can download the
pre-compiled executable directly.

1\. Download the \`\[p2p-chat.exe\]\` file directly from this
repository\'s main page. 2. Save the \`.exe\` file to a new folder on
your computer.

\## Getting Started

Follow these steps to start a chat between two peers (Peer A and Peer B)
on your tailnet.

1\. \*\*Ensure Tailscale is running\*\* on both devices. \`\`\`bash
tailscale up \`\`\`

2\. \*\*Find your Tailscale IPs.\*\* \* You can find your own IP with:
\`tailscale ip -4\` \* You can find all device IPs in your \[Tailscale
Admin Console\](https://login.tailscale.com/admin/machines). \* Let\'s
assume: \* Peer A\'s IP is: \`100.10.20.30\` \* Peer B\'s IP is:
\`100.10.20.40\`

3\. \*\*Run the application.\*\*

.\\p2p-chat.exe \`\`\`

\*\*On Peer B (The \"connector\"):\*\*

.\\p2p-chat.exe \--connect 100.10.20.30 \`\`\`

4\. \*\*Start Chatting!\*\* The two peers are now connected directly.
