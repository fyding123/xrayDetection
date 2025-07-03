import os
import re
from fabric import Connection
class util:
    base_path = os.path.dirname(os.path.dirname(__file__))
    SSH_KEY_PATH = os.path.expanduser("~/.ssh/id_xray")
    @classmethod
    def str_to_bool(cls, value) -> bool:
        return value.strip().lower() == "true"

    @classmethod
    def print_result(cls, message):
        if __name__ == "__main__":
            print(message)

    @classmethod
    def print_msg(cls, message, debug=False):
        if debug:
            print(message)
    
    @classmethod
    def get_serverlist_domain(cls):
        # Construct the path to the JSON file
        base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        serverlist_folder = os.path.join(base_path, "serverlist")
        json_file_name = "ir_all_serverlist.json"  # Replace with your actual JSON file name
        json_file_path = os.path.join(serverlist_folder, json_file_name)

        # Load the JSON data from the file
        with open(json_file_path, 'r') as file:
            data  = file.read()
        
        # Extract all domains
        domains =  cls.extract_domains(data)
        return domains

    @classmethod
    def extract_domains(cls, json_data):
       # Use regex to find all domain values
        return re.findall(r'"domain":\s*"(.*?)"', json_data)


    @classmethod
    def connect_with_fallback(cls, ip_address: str, port_num: int = 22) -> Connection:
        try:
            pwd ="Smart@123Fox!Run"
            # Attempt to connect using the password key
            conn = Connection(
                host=ip_address,
                user="root",
                connect_kwargs={"password": pwd},
                connect_timeout=5,
                port=port_num,
            )
            conn.run("echo 'Connected(password)'", hide=True, timeout=3)
            return conn
        except Exception:
            try:
                conn = Connection(
                    host=ip_address,
                    user="root",
                    connect_kwargs={"key_filename": cls.SSH_KEY_PATH},
                    connect_timeout=5,
                )
                # Test the connection
                conn.run("echo 'Connected(ssh key)'", hide=True, timeout=3)
                return conn
            except Exception:
                print(" connection fail.")
        return None
    
    @classmethod
    def copy_files_to_remote(
        cls, ipaddress: str, local_files, remote_directory, port=22
    ):
        host = ipaddress
        conn = util.connect_with_fallback(host, port)
        if conn is None:
            error_message =f"sync_files_to_remote: can't make it connection {ipaddress}"
            print(error_message)
            return
        try:
            # Ensure the remote directory exists
            conn.run(f"mkdir -p {remote_directory} && cd {remote_directory}")
            # Copy each file to the remote directory
            for file in local_files:
                if os.path.isfile(file):  # Check if file exists
                    conn.put(file, remote=remote_directory)

        except Exception as e:
            error_message = f"can't copy the file to {ipaddress}, An error occurred: {e}"
            error_message = str(error_message)[0:450] 

        finally:
            if conn and conn.is_connected:
                conn.close()
 