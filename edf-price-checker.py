#!/bin/python3
from http.server import BaseHTTPRequestHandler, HTTPServer
import csv
import requests
import os
import threading
import time
import signal
import sys
from dotenv import load_dotenv

load_dotenv()

P_SOUSCRITE = "9"

cache_file = os.getenv('CACHE_FILE', '/tmp/edf')
remote_dataset_url = os.getenv('REMOTE_DATASET_URL')
refresh_interval = int(os.getenv('REFRESH_INTERVAL', 86400))
port = int(os.getenv('PORT', 9494))

print(f"Cache file: {cache_file}")
print(f"Remote dataset URL: {remote_dataset_url}")
print(f"Refresh interval: {refresh_interval}")
print(f"Port: {port}")

def update_cache():
    while True:
        try:
            print(f"Updating cache from {remote_dataset_url}...")
            response = requests.get(remote_dataset_url)
            response.raise_for_status()
            with open(cache_file, 'wb') as f:
                f.write(response.content)
            print("Cache updated successfully.")
        except Exception as e:
            print(f"Failed to update cache: {e}")
        
        time.sleep(refresh_interval)

class RequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            
            if not os.path.exists(cache_file):
                self.wfile.write(b'{"error": "Data not available yet"}')
                return

            with open(cache_file, mode='r', encoding='utf-8') as fichier:
                cr = csv.reader(fichier, delimiter=';')
                my_list = list(cr)
                for row in my_list:
                    if row[1] == '' and row[2] == P_SOUSCRITE:
                        json_data = '{"PART_FIXE_TTC": ' + row[4].replace(",", ".") + ', "PART_VARIABLE_HC_TTC": ' + row[6].replace(",", ".") + ', "PART_VARIABLE_HP_TTC": ' + row[8].replace(",", ".") + '}'
                        self.wfile.write(json_data.encode('utf-8'))
        except BrokenPipeError:
            print("Broken pipe encountered.")
        except Exception as e:
            print(f"An error occurred: {e}")

def run(server_class=HTTPServer, handler_class=RequestHandler):
    # Start the cache updater in a background thread
    cache_thread = threading.Thread(target=update_cache, daemon=True)
    cache_thread.start()

    server_address = ('', port)
    httpd = server_class(server_address, handler_class)
    print(f"Starting edf_prix_9kv_api server on {port}")

    def signal_handler(sig, frame):
        print("\nShutting down server...")
        # Shutdown needs to run in a separate thread to unblock serve_forever
        threading.Thread(target=httpd.shutdown).start()

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    httpd.serve_forever()
    httpd.server_close()
    print("Server stopped.")

if __name__ == "__main__":
    run()
