## AWS EC2 Start Automation


# ec2_instances = [
#     "i-001",
#     "i-002",
#     "i-003"
# ]

# for instance in ec2_instances:
#     print(f"Starting EC2 Instance: {instance}")


## Imagine you need to deploy an application on all production servers:

# prod_servers = [
#     "prod-web01",
#     "prod-web02",
#     "prod-app01",
#     "prod-db01"
# ]

# for server in prod_servers:
#     print(f"Connecting to {server}")
#     print("Pulling latest code")
#     print("Restarting services")
#     print(f"Deployment completed on {server}")
#     print("-" * 40)

## print("=" * 50)
#  print("*" * 20)
#    

servers = ["prod-web01", "prod-web02"]

for server in servers:
    print("=" * 50)
    print(f"Starting deployment on {server}")
    print("=" * 50)