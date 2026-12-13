import os

def check_server(server):
    response = os.system(f"ping -c 1 {server}")

    if response == 0:
        print(f"{server} is UP")
    else:
        print(f"{server} is DOWN")

check_server("google.com")
check_server("github.com")
check_server("aws.amazon.com")