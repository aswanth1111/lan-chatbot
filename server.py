# server.py - Complete Code with Broadcasting

import socket
import threading
import sys

# --- Configuration ---
HOST = '0.0.0.0'  # Listen on all interfaces
PORT = 65432      # Port must match the client's port

# Global storage for clients and a lock for thread-safe access
clients = []      # List to hold client socket objects
lock = threading.Lock() 

# --- Core Functions ---

def broadcast(message, sender_conn=None):
    """
    Sends an encoded message (bytes) to all connected clients, 
    excluding the sender if specified.
    """
    # Ensure the message is encoded if it's a string
    if isinstance(message, str):
        message = message.encode('utf-8')
        
    with lock:
        # Create a list copy to safely handle removal during iteration
        clients_to_remove = [] 
        for client in clients:
            if client != sender_conn: 
                try:
                    client.send(message)
                except:
                    # Mark the faulty connection for removal
                    clients_to_remove.append(client)
                    
        # Remove any clients that failed to receive the message
        for client in clients_to_remove:
            client.close()
            if client in clients:
                clients.remove(client)

def handle_client(conn, addr):
    """
    Handles receiving messages from a single connected client.
    """
    # Add the new client to the global list
    with lock:
        clients.append(conn)
        
    print(f"[NEW CONNECTION] {addr[0]} connected. Total active clients: {len(clients)}")
    
    try:
        while True:
            # Receive data
            data = conn.recv(1024)
            if not data:
                break # Client disconnected
            
            # Print the message locally
            message_str = data.decode('utf-8')
            print(f"\n[RECEIVED from {addr[0]}] {message_str}")
            
            # Broadcast the received raw data (including username) to all others
            broadcast(data, conn) 
            
    except ConnectionResetError:
        print(f"[DISCONNECTED] {addr[0]} forcibly closed the connection.")
    except Exception as e:
        print(f"[ERROR] Connection handling error with {addr[0]}: {e}")
    finally:
        # Remove client from the global list and close connection
        with lock:
            if conn in clients:
                clients.remove(conn)
        conn.close()
        print(f"[CLOSED] Connection with {addr[0]} closed. Active clients: {len(clients)}")

def accept_connections(server_socket):
    """
    Continuously accepts new connections and starts a new thread for each.
    """
    while True:
        try:
            conn, addr = server_socket.accept()
            # Start a thread to handle this specific client
            client_handler = threading.Thread(target=handle_client, args=(conn, addr))
            client_handler.start()
        except socket.error:
            # Socket error likely occurs during server shutdown
            break

def start_server():
    """
    Main function to set up the server and handle host input.
    """
    try:
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_socket.bind((HOST, PORT))
        server_socket.listen(5)
        
        print("--- Chat Server Running ---")
        print(f"[LISTENING] Server is listening on port {PORT}")
        
    except Exception as e:
        print(f"[FATAL ERROR] Could not start server: {e}")
        return

    # Start thread dedicated to accepting new connections
    accept_thread = threading.Thread(target=accept_connections, args=(server_socket,))
    accept_thread.daemon = True
    accept_thread.start()

    # Server Host Chat/Broadcast Mode
    print("\n--- Server Host Chat Mode ---")
    print("Type message to broadcast to ALL clients, or press Ctrl+C to stop the server.")
    
    try:
        while True:
            # Get input from the server host
            host_message = input("Server Broadcast > ")
            
            # Prepend a server identifier
            full_message = f"[SERVER BROADCAST]: {host_message}"
            broadcast(full_message)

    except KeyboardInterrupt:
        print("\n[SHUTDOWN] Server is shutting down...")
    except Exception as e:
        print(f"\n[ERROR] Main loop error: {e}")
    finally:
        # Clean shutdown
        server_socket.close()
        # Ensure all client threads can exit
        for client in clients:
            try:
                client.close()
            except:
                pass
        print("[SHUTDOWN COMPLETE]")

if __name__ == "__main__":
    start_server()