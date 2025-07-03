import json
import subprocess
import sys
import re
import concurrent.futures
from model.enum_class import STATUS
from model.domains_running_entity import Domains_running_entity
from model.domain_entity import Domain_entity

def ensure_www(domain: str) -> str:
    # Check if the domain already contains 'www.'
    if domain.startswith("www."):
        return domain  # Return as-is if 'www.' is present
    else:
        return "www." + domain  # Add 'www.' if not present
    

def process_websites_in_batches(websites, dest, batch_size=20):
    results = []

    # Use ThreadPoolExecutor for parallel processing
    with concurrent.futures.ThreadPoolExecutor(max_workers=batch_size) as executor:
        # Submit tasks for all websites
        future_to_website = {
            executor.submit(process_website, website, dest): website for website in websites
        }

        # Collect results as they complete
        for future in concurrent.futures.as_completed(future_to_website):
            result = future.result()
            if result is not None:
                results.append(result)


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


def curl_website(domain_name, dest,_url):
    # first run the ping
    if get_packet_loss(domain_name, 10) < 50:
    # if ping work but conneciton timeout, then we conclude blocked mightbe
    # Run the curl command as a subprocess
        result = subprocess.run(
            ["curl", "-k", _url],
            check= True,
            capture_output=True,
            text=True,
            timeout=30
        )
        result_data = json.loads(result.stdout)
        if "tx" in result_data:
            Domains_running_entity.upsert(domain_name=domain_name, dest=dest, status= STATUS.ONLINE.value)
        else:
            Domains_running_entity.upsert(domain_name=domain_name, dest=dest, status= STATUS.BLOCKED_CONFIRMATION_PENDING.value)
    else:
        Domains_running_entity.upsert(domain_name=domain_name, dest=dest, status= STATUS.PING_WEB_FAIL.value)


def process_website(website, dest):
    if website is None:
        return
    # Construct the URL to fetch data
    domain_name = website["domain_name"]
    domain_name = ensure_www(domain_name)
    url = f"https://{domain_name}/core/info.html"
    try:
        curl_website(domain_name,dest,url)
    except Exception as _:
        Domains_running_entity.upsert(domain_name=domain_name, dest=dest, status= STATUS.BLOCKED_CONFIRMATION_PENDING.value)


if __name__ == "__main__":
    try:
        _dest = 'ru' #sys.argv[1]
        _domains = Domain_entity.get_online_domains(_dest)
        if _domains is None:
            print("no server found to collect yet.")
            sys.exit(0)
        process_websites_in_batches(_domains, _dest)
    except Exception as e:
        print(str(e))
    
