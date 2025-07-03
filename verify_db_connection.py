#!/usr/bin/env python3
import os
import mysql.connector

base_path = os.path.dirname(__file__)  # Get the directory of the current script
print(f"the script base_path: {base_path}")
username = "root"
password = "2#ProjectHash$"
host = "172.236.192.185"
database = "vpn_trow"
connection = None
try:
    connection = mysql.connector.connect(host=host, user=username, password=password, connect_timeout=15)
    if connection.is_connected():
        print(f"Successfully connected to {database} MySQL as root user.")
finally:
    try:
        if 'connection' in locals() and connection.is_connected():
            connection.close()
            print("MySQL connection is closed.")
    except Exception as close_error:
        print("Error while closing the connection:", close_error)
