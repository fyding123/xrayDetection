#!/usr/bin/env python
import os
import random

from util.utility import util
# only need to make sure the domain is registered to cf
if __name__ == "__main__":
    try:
        event_name = f"SYNC-SERVERLIST-RU-IR_{random.randint(0000, 9999)}"
        title = "VPN Sync serverlist file with Ru and IR" 
        #this is right level of the structure
        base_path = os.path.dirname(os.path.abspath(__file__))
        serverlist_folder = os.path.join(base_path, "serverlist")
        ru_file = f"{serverlist_folder}/ru_all_serverlist.json"
        ir_file = f"{serverlist_folder}/ir_all_serverlist.json"
        trow_file = f"{serverlist_folder}/trow_all_serverlist.json"
        ir="158.58.188.206"
        files = []
        files.append(ru_file)
        files.append(ir_file)
        files.append(trow_file)
        util.copy_files_to_remote(
            ir, 
            files, 
            remote_directory="/etc/v2ray-agent/serverlist")
    except Exception as e:
        print(str(e))
