import os
import sys
import concurrent.futures
from fabric import Connection
from model.inventory_entity import Inventory_entity
 

def process_ips_in_batches(_ips, batch_size=20):
    results = []

    # Use ThreadPoolExecutor for parallel processing
    with concurrent.futures.ThreadPoolExecutor(max_workers=batch_size) as executor:
        # Submit tasks for all websites
        future_to_ip = {
            executor.submit(process_ip, ip): ip for ip in _ips
        }

        # Collect results as they complete
        for future in concurrent.futures.as_completed(future_to_ip):
            result = future.result()
            if result is not None:
                results.append(result)
                # print(
                #     "Processed."
                # )


def process_ip(ipaddress):
    if ipaddress is None:
        return
    # Connection details
    remote_host = "ipv4"
    remote_user = "root"
    remote_password = "Smart@123Fox!Run"  # Use SSH key for better security if possible
    directory_to_check = "/etc/v2ray-agent"

    # Establish the connection
    try:
        conn = Connection(host=remote_host, user=remote_user, connect_kwargs={"password": remote_password})
        # Check if the directory exists
        result = conn.run(f'test -d "{directory_to_check}" && echo "exists" || echo "not exists"', hide=True)
        # Print the result
        if "exists" in result.stdout.strip():
            print(f"The directory '{directory_to_check}' exists on {remote_host}.")
        else:
            print(f"The directory '{directory_to_check}' does not exist on {remote_host}.")
    except Exception as e:
        print(f"Error connecting to the remote host: {e}")
    finally:
        if conn and conn.is_connected:
            conn.close()



if __name__ == "__main__":
    base_path = os.path.dirname(__file__)  # Get the directory of the current script
    #print(f"the script base_path: {base_path}")
    ips = Inventory_entity.getInstance()
    if ips is None:
        # print("no server found to collect yet.")
        sys.exit(0)
    process_ips_in_batches(ips)
    