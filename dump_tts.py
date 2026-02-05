import socket
import json
import os
import binascii

HOST = "piper"
PORT = 10200
OUTPUT = "tts_dump.bin"

def dump_tts():
    text = "Hello world"
    event = {
        "type": "synthesize",
        "data": {
            "text": text
        }
    }
    
    print(f"Connecting to {HOST}:{PORT}...")
    try:
        with socket.create_connection((HOST, PORT), timeout=10) as sock:
            print("Connected. Sending request...")
            sock.sendall((json.dumps(event) + "\n").encode('utf-8'))
            
            all_data = bytearray()
            try:
                while True:
                    chunk = sock.recv(4096)
                    if not chunk:
                        print("Socket closed by server.")
                        break
                    print(f"Received chunk: {len(chunk)} bytes")
                    all_data.extend(chunk)
            except socket.timeout:
                print("Socket timed out (no more data).")
            
            print(f"Total received: {len(all_data)} bytes.")
            
            with open(OUTPUT, "wb") as f:
                f.write(all_data)
                
            print(f"Dumped to {OUTPUT}")
            
            # Print hex dump of first 200 bytes
            print("Hex Dump (first 200 bytes):")
            print(binascii.hexlify(all_data[:200]).decode('utf-8'))
            
            # Print as string (replacing non-printable)
            printable = "".join([chr(b) if 32 <= b <= 126 else '.' for b in all_data[:200]])
            print("String View:")
            print(printable)

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    dump_tts()
