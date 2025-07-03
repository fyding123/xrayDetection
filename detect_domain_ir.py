import re
import subprocess
import sys
import concurrent.futures 
import requests
from model.enum_class import STATUS
from util.utility import util

def ensure_www(domain: str) -> str:
    # Check if the domain already contains 'www.'
    if domain.startswith("www."):
        return domain  # Return as-is if 'www.' is present
    else:
        return "www." + domain  # Add 'www.' if not present
    

def process_websites_in_batches(websites, batch_size=20):
    results = []

    # Use ThreadPoolExecutor for parallel processing
    with concurrent.futures.ThreadPoolExecutor(max_workers=batch_size) as executor:
        # Submit tasks for all websites
        future_to_website = {
            executor.submit(process_website, website): website for website in websites
        }

        # Collect results as they complete
        for future in concurrent.futures.as_completed(future_to_website):
            result = future.result()
            if result is not None:
                results.append(result)
                # print(
                #     f"Processed: {result['website']}, TX: {result.get('tx')}, RX: {result.get('rx')}"
                # )

def update_status(domain_name, status):
    url = "https://dshrimp.com/ir-update"  # Replace with the actual server IP or hostname
    payload = {
        "content": {
            "domain_name": f"{domain_name}",
            "status": f"{status}",
            "app": "ir_agent"
        }
    }
    try:
        # Send the POST request with the JSON payload
        response = requests.post(url, json=payload, timeout=30)
        # Check the response status code
        if response.status_code != 200:
            print(f"Error: {response.status_code}, Details: {response.text}")

    except requests.RequestException as e:
        print(f"Request failed: {e}")


def get_packet_loss(host:str, timeout:int)->bool|None:
    try:
        # Run the ping command (Linux/macOS version)
        result = subprocess.run(
            ["ping", "-c", "4", "-W", str(timeout), host],              # For Windows, replace "-c" with "-n"
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=True
        )
        output = result.stdout
        # Extract packet loss using regex
        match = re.search(r'([\d.]+)% packet loss', output)
        if match:
            packet_loss = float(match.group(1))  # Get the number before '% packet loss'
            return packet_loss
        else:
            return None
    except Exception as _:
        return None


def curl_website(domain_name, _url):
    # first run the ping
    if get_packet_loss(domain_name, 10) < 50:
    # if ping work but conneciton timeout, then we conclude blocked mightbe
     # Run the curl command as a subprocess
        result = subprocess.run(
            ["curl", "-k", _url],
            check=True,
            capture_output=True,
            text=True,
            timeout=60
        )
        if result.returncode in  (7, 4):
            print(f"{domain_name} blocked with return {result.returncode}")
            update_status(domain_name=domain_name, status= STATUS.BLOCKED_CONFIRMATION_PENDING.value)
        else:
            update_status(domain_name=domain_name, status= STATUS.ONLINE.value)
    else:
        update_status(domain_name=domain_name, status= STATUS.PING_WEB_FAIL.value)


def process_website(website):
    if website is None:
        return
    # Construct the URL to fetch data
    domain_name = ensure_www(website)
    url = f"https://{domain_name}/core/info.html"
    try:
        curl_website(domain_name,url)
    except Exception as _:
        update_status(domain_name=domain_name, status= STATUS.BLOCKED_CONFIRMATION_PENDING.value)

if __name__ == "__main__":
    try:
        domains = util.get_serverlist_domain()
        if domains is None:
            sys.exit(0)
        process_websites_in_batches(domains)
    except Exception as e:
        print(str(e))
    
#  steps to analys the ir domain 158.58.188.206
# first curl 
#  curl -k https://www.heredassig36.shop/core/info.html
# {"rx": 2183, "tx": 1437, "cpu_load": 0, "memory_usage": 0.02, "disk_usage": 3}
# second api server
