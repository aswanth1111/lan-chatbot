# client.py

import socket
import threading
import sys

# --- Configuration ---
# !!! CHANGE THIS !!! Set this to the LAN IP address of the machine running server.py
SERVER_HOST = 192.168.1.23 
SERVER_PORT = 65432

# Get the desired chat name from the user
USERNAME = input("Enter your chat name: ")

# --- Client Functions ---
def receive_messages(client_socket):
    """
    Continuously listens for messages from the server/network.
    """
    while True:
        try:
            # Receive data from the server
            message = client_socket.recv(1024).decode('utf-8')
            if not message:
                # Connection was lost or server shut down
                print("\n[CONNECTION LOST] Server disconnected. Press Enter to exit.")
                client_socket.close()
                sys.exit()
                
            # Print the received message to the client's console
            print(f"\n{message}")
            
        except OSError: 
            # This often occurs when the socket is closed during the recv() call
            break
        except Exception as e:
            print(f"[RECEIVE ERROR] {e}")
            client_socket.close()
            break

def send_messages(client_socket):
    """
    Allows the user to type and send messages to the server.
    """
    while True:
        try:
            # Get user input. The empty input() prompt keeps the user interface clean.
            message = input("")
            
            # Prefix the message with the username for identification on the server
            full_message = f"<{USERNAME}>: {message}"
            
            # Send the encoded message to the server
            client_socket.send(full_message.encode('utf-8'))
            
        except EOFError: 
            # User pressed Ctrl+D, indicating manual disconnect
            print("\n[DISCONNECTING] Sending EOF signal...")
            client_socket.close()
            break
        except KeyboardInterrupt:
            # User pressed Ctrl+C
            print("\n[DISCONNECTING] Via Keyboard Interrupt...")
            client_socket.close()
            break
        except Exception as e:
            print(f"[SEND ERROR] {e}")
            client_socket.close()
            break

def start_client():
    """
    Initializes the client, connects to the server, and starts send/receive threads.
    """
    try:
        # Create a socket object
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        
        # Connect to the server
        client_socket.connect((SERVER_HOST, SERVER_PORT))
        print(f"[CONNECTED] Connected to {SERVER_HOST}:{SERVER_PORT}")
        
        # Immediately send a greeting to the server to identify this client
        client_socket.send(f"--- {USERNAME} has joined the chat. ---".encode('utf-8'))
        
    except ConnectionRefusedError:
        print(f"[ERROR] Connection refused. Is the server running at {SERVER_HOST}:{SERVER_PORT}?")
        return
    except socket.gaierror:
        print(f"[ERROR] Invalid host address: {SERVER_HOST}. Please check the IP configuration.")
        return
    except Exception as e:
        print(f"[ERROR] Failed to start client: {e}")
        return

    # Start a separate thread to handle receiving messages so it doesn't block sending
    receive_thread = threading.Thread(target=receive_messages, args=(client_socket,))
    # Setting as daemon allows the main program to exit even if this thread is running
    receive_thread.daemon = True 
    receive_thread.start()

    # Start the sending function on the main thread
    print("\n--- Chat Started ---")
    print("Type your message and press Enter to send. Press Ctrl+C to disconnect.")
    send_messages(client_socket)

if __name__ == "__main__":
    start_client()
