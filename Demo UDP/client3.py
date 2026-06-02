import socket
import threading

# Konfigurasi
SERVER_IP   = '127.0.0.1'
SERVER_PORT = 9999
USERNAME    = 'Charlie'
LOCAL_PORT  = 9973         


server_addr = (SERVER_IP, SERVER_PORT)


def receive_loop(sock: socket.socket):
    """Thread penerima pesan dari server."""
    while True:
        try:
            data, _ = sock.recvfrom(4096)
            print(f"\r{data.decode(errors='replace')}\n[{USERNAME}] > ", end='', flush=True)
        except OSError:
            break
        except Exception as e:
            print(f"\n[ERROR] {e}")
            break


def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(('', LOCAL_PORT))

    print("=" * 50)
    print(f"  UDP CHATROOM  —  Client 3  ({USERNAME})")
    print(f"  Local port : {LOCAL_PORT}")
    print(f"  Server     : {SERVER_IP}:{SERVER_PORT}")
    print("  Ketik pesan lalu Enter. /quit untuk keluar.")
    print("=" * 50)

    
    sock.sendto(USERNAME.encode(), server_addr)

    
    threading.Thread(target=receive_loop, args=(sock,), daemon=True).start()

    try:
        while True:
            msg = input(f"[{USERNAME}] > ").strip()
            if not msg:
                continue
            sock.sendto(msg.encode(), server_addr)
            if msg.lower() == "/quit":
                print("Keluar dari chatroom.")
                break
    except (KeyboardInterrupt, EOFError):
        sock.sendto("/quit".encode(), server_addr)
        print("\nKeluar.")
    finally:
        sock.close()


if __name__ == "__main__":
    main()