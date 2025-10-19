import socket
import threading
import time
from tkinter import *
from tkinter import scrolledtext, messagebox, filedialog
import pyaudio

# TCP port for chat + file transfers
PORT = 5050
BUFFER = 4096

# UDP port for real-time voice streaming
UDP_PORT = PORT + 1

class ChatApp:
    def __init__(self, root):
        self.root = root
        root.title("P2P Chat")

        # --- Networking state ---
        self.tcp_sock = None
        self.conn = None
        self.running = False
        self.peer_ip = None

        # --- Voice (UDP) state ---
        self.voice_running = False
        self.udp_sock = None
        self.udp_peer = None

        # --- PyAudio setup ---
        self.audio = pyaudio.PyAudio()
        self.CHUNK = 512
        self.FORMAT = pyaudio.paInt16
        self.CHANNELS = 1
        self.RATE = 44100

        # --- UI Setup ---
        top = Frame(root)
        top.pack(padx=8, pady=6, fill='x')

        Label(top, text="Your name:").grid(row=0, column=0)
        self.name_entry = Entry(top); self.name_entry.grid(row=0, column=1)

        Label(top, text="Peer IP / Hostname:").grid(row=0, column=3)
        self.ip_entry = Entry(top); self.ip_entry.grid(row=0, column=4)

        Button(top, text="Host", command=self.start_host).grid(row=1, column=0, padx=6)
        Button(top, text="Connect", command=self.start_join).grid(row=0, column=5, padx=6)

        self.chat = scrolledtext.ScrolledText(root, state='disabled', width=70, height=20)
        self.chat.pack(padx=8, pady=6)

        bottom = Frame(root)
        bottom.pack(padx=8, pady=6, fill='x')

        self.msg_entry = Entry(bottom)
        self.msg_entry.pack(side='left', fill='x', expand=True)
        self.msg_entry.bind('<Return>', lambda e: self.send_message())

        Button(bottom, text="Send", command=self.send_message).pack(side='right')
        Button(bottom, text="Send file", command=self.send_file).pack(side='right', padx=6)
        Button(bottom, text="🎙 Start Voice", command=self.start_voice_chat).pack(side='left', padx=5)
        Button(bottom, text="⏹ Stop Voice", command=self.stop_voice_chat).pack(side='left', padx=5)

    # -------------------
    # UI helper
    # -------------------
    def log(self, text):
        self.chat.configure(state='normal')
        self.chat.insert('end', text + '\n')
        self.chat.configure(state='disabled')
        self.chat.see('end')

    # -------------------
    # HOST: TCP server
    # -------------------
    def start_host(self):
        try:
            self.tcp_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.tcp_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.tcp_sock.bind(('0.0.0.0', PORT))
            self.tcp_sock.listen(1)
        except Exception as e:
            messagebox.showerror("Error", f"Could not start host: {e}")
            return

        threading.Thread(target=self.accept_thread, daemon=True).start()
        self.log("Listening for connection... (share your Tailscale IP or hostname)")

    def accept_thread(self):
        self.conn, addr = self.tcp_sock.accept()
        self.peer_ip = addr[0]
        self.log(f"Connected (TCP): {addr}")
        self.running = True
        threading.Thread(target=self.receive_thread, daemon=True).start()

    # -------------------
    # CLIENT: Connect via Tailscale hostname or IP
    # -------------------
    def start_join(self):
        peer = self.ip_entry.get().strip()
        if not peer:
            messagebox.showinfo("Info", "Enter peer Tailscale IP or hostname first")
            return

        # Resolve hostname (supports Tailscale Magic DNS)
        try:
            peer_ip = socket.gethostbyname(peer)
        except socket.gaierror:
            messagebox.showerror(
                "Error",
                f"Could not resolve '{peer}'.\n"
                "Make sure host is running and Magic DNS or Tailscale IP is used."
            )
            return

        try:
            self.conn = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.conn.connect((peer_ip, PORT))
        except Exception as e:
            messagebox.showerror("Error", f"Could not connect: {e}")
            return

        self.peer_ip = peer_ip
        self.log(f"Connected to {peer} ({peer_ip}) (TCP)")
        self.running = True
        threading.Thread(target=self.receive_thread, daemon=True).start()

    # -------------------
    # TCP receive loop
    # -------------------
    def receive_thread(self):
        while self.running:
            try:
                data = self.conn.recv(BUFFER)
                if not data:
                    break
                try:
                    text = data.decode()
                except UnicodeDecodeError:
                    continue

                if text.startswith("FILE::"):
                    try:
                        parts = text.strip().split("::")
                        filename = parts[1]
                        size = int(parts[2])
                    except Exception:
                        self.log("Invalid file header received.")
                        continue

                    self.log(f"Receiving file: {filename} ({size} bytes)")
                    received = b""
                    while len(received) < size:
                        chunk = self.conn.recv(BUFFER)
                        if not chunk:
                            break
                        received += chunk
                    try:
                        with open(filename, "wb") as f:
                            f.write(received)
                        self.log(f"File saved as: {filename}")
                    except Exception as e:
                        self.log(f"Failed to save file: {e}")
                else:
                    self.log(text)

            except Exception as e:
                print("TCP receive error:", e)
                break

        self.log("TCP connection closed")
        self.running = False

    # -------------------
    # Send chat message
    # -------------------
    def send_message(self):
        if not self.running or not self.conn:
            messagebox.showinfo("Info", "Not connected")
            return
        name = self.name_entry.get().strip() or "Anon"
        msg = self.msg_entry.get().strip()
        if not msg:
            return
        full = f"{name}: {msg}"
        try:
            self.conn.sendall(full.encode())
            self.log(full)
            self.msg_entry.delete(0, 'end')
        except Exception as e:
            messagebox.showerror("Error", f"Send failed: {e}")

    # -------------------
    # Send file
    # -------------------
    def send_file(self):
        if not self.running or not self.conn:
            messagebox.showinfo("Info", "Not connected")
            return

        file_path = filedialog.askopenfilename(title="Select file to send")
        if not file_path:
            return
        try:
            with open(file_path, "rb") as f:
                data = f.read()

            header = f"FILE::{file_path.split('/')[-1]}::{len(data)}".encode()
            self.conn.sendall(header)
            time.sleep(0.05)
            self.conn.sendall(data)
            self.log(f"Sent File: {file_path.split('/')[-1]}")
        except Exception as e:
            messagebox.showerror("Error", f"File send failed: {e}")

    # -------------------
    # Voice (UDP)
    # -------------------
    def start_voice_chat(self):
        if not self.peer_ip:
            messagebox.showinfo("Info", "Peer IP not known. Connect first.")
            return
        if self.voice_running:
            return

        try:
            self.udp_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.udp_sock.bind(('0.0.0.0', UDP_PORT))
            self.udp_peer = (self.peer_ip, UDP_PORT)
        except Exception as e:
            messagebox.showerror("Error", f"Could not open UDP socket: {e}")
            return

        self.voice_running = True
        threading.Thread(target=self.udp_receive_loop, daemon=True).start()
        threading.Thread(target=self.udp_send_loop, daemon=True).start()
        self.log("🎤 Voice chat started (UDP) — use headphones for best results")

    def stop_voice_chat(self):
        self.voice_running = False
        try:
            if self.udp_sock:
                self.udp_sock.close()
                self.udp_sock = None
        except:
            pass
        self.log("🛑 Voice chat stopped")

    def udp_send_loop(self):
        try:
            stream = self.audio.open(format=self.FORMAT,
                                     channels=self.CHANNELS,
                                     rate=self.RATE,
                                     input=True,
                                     frames_per_buffer=self.CHUNK)
        except Exception as e:
            self.log(f"Audio input error: {e}")
            self.voice_running = False
            return

        while self.voice_running:
            try:
                data = stream.read(self.CHUNK, exception_on_overflow=False)
                if self.udp_sock and self.udp_peer:
                    self.udp_sock.sendto(data, self.udp_peer)
                time.sleep(0.002)
            except Exception as e:
                print("UDP send error:", e)
                break

        try:
            stream.stop_stream()
            stream.close()
        except:
            pass

    def udp_receive_loop(self):
        try:
            stream = self.audio.open(format=self.FORMAT,
                                     channels=self.CHANNELS,
                                     rate=self.RATE,
                                     output=True,
                                     frames_per_buffer=self.CHUNK)
        except Exception as e:
            self.log(f"Audio output error: {e}")
            self.voice_running = False
            return

        self.udp_sock.settimeout(0.5)
        while self.voice_running:
            try:
                data, addr = self.udp_sock.recvfrom(self.CHUNK * 4)
                if data:
                    stream.write(data)
            except socket.timeout:
                continue
            except Exception as e:
                print("UDP receive error:", e)
                break

        try:
            stream.stop_stream()
            stream.close()
        except:
            pass

# -------------------
# MAIN
# -------------------
if __name__ == "__main__":
    root = Tk()
    app = ChatApp(root)
    root.mainloop()
