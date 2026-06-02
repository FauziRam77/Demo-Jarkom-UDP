import socket
import threading

# Konfigurasi server
HOST = '0.0.0.0'
PORT = 9999

#  {(ip, port): username}
clients = {}
clients_lock = threading.Lock()

def broadcast(message: str, sender_addr=None):
    
    with clients_lock:
        targets = [(addr, name) for addr, name in clients.items() if addr != sender_addr]

    for addr, _ in targets:
        try:
            server_socket.sendto(message.encode(), addr)
        except Exception as e:
            print(f"[ERROR] Gagal kirim ke {addr}: {e}")

def handle_message(data: str, addr):
    
    with clients_lock:
        known = addr in clients

    if not known:
        # Client mendaftar
        username = data.strip()
        with clients_lock:
            clients[addr] = username
        welcome = f"[SERVER] Selamat Datang di Chatroom, {username}!"
        server_socket.sendto(welcome.encode(), addr)
        print(f"[+] Client baru: {username} dari {addr[0]}:{addr[1]}")

        # Beritahu client lain
        notif = f"[SERVER] {username} ({addr[0]}:{addr[1]}) joined"
        broadcast(notif, sender_addr=addr)
    else:
        with clients_lock:
            username = clients[addr]

        if data.strip().lower() == "/quit":
            with clients_lock:
                del clients[addr]
            print(f"[-] {username} ({addr[0]}:{addr[1]}) keluar")
            bye = f"[SERVER] {username} telah keluar dari chatroom."
            broadcast(bye)
        else:
            
            formatted = f"{username} > {data}"
            print(f"[MSG] {formatted}")
            
            broadcast(formatted, sender_addr=addr)

def receive_loop():
    
    print(f"[SERVER] UDP Chat Server berjalan di {HOST}:{PORT}")
    print("[SERVER] Menunggu koneksi client...\n")
    while True:
        try:
            data, addr = server_socket.recvfrom(4096)
            msg = data.decode(errors='replace')
            threading.Thread(target=handle_message, args=(msg, addr), daemon=True).start()
        except Exception as e:
            print(f"[ERROR] {e}")
            break

if __name__ == "__main__":
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind((HOST, PORT))
    receive_loop()
