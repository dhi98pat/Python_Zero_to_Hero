## Use Case: Gather EC2 instance information and generate a deployment report.

import boto3
from datetime import datetime

# ==========================
# Numeric Data Types
# ==========================

total_instances = 0           # int
monthly_cost = 245.75         # float
cpu_utilization = 72.5        # float

# ==========================
# Sequence Types
# ==========================

instance_ids = []             # list
regions = ("us-east-1", "ap-south-1")  # tuple
deployment_message = "AWS DevOps Automation Report"  # string

# ==========================
# Mapping Type
# ==========================

instance_details = {}         # dictionary

# ==========================
# Set Types
# ==========================

unique_instance_types = set()

# ==========================
# Boolean Type
# ==========================

is_production = True

# ==========================
# Binary Types
# ==========================

report_content = b"AWS Inventory Report"  # bytes

# ==========================
# None Type
# ==========================

last_backup_time = None

# Create AWS EC2 Client
ec2 = boto3.client("ec2", region_name="ap-south-1")

# Fetch EC2 Instances
response = ec2.describe_instances()

for reservation in response["Reservations"]:
    for instance in reservation["Instances"]:

        instance_id = instance["InstanceId"]
        instance_type = instance["InstanceType"]
        state = instance["State"]["Name"]

        total_instances += 1

        instance_ids.append(instance_id)

        unique_instance_types.add(instance_type)

        instance_details[instance_id] = {
            "type": instance_type,
            "state": state
        }

# Print Report
print("\n" + deployment_message)
print("-" * 50)

print(f"Total Instances: {total_instances}")
print(f"Monthly Cost Estimate: ${monthly_cost}")
print(f"CPU Utilization: {cpu_utilization}%")
print(f"Production Environment: {is_production}")

print("\nInstance IDs:")
for iid in instance_ids:
    print(iid)

print("\nInstance Details:")
for iid, details in instance_details.items():
    print(f"{iid} -> {details}")

print("\nUnique Instance Types:")
print(unique_instance_types)

print("\nBinary Report Data:")
print(report_content)

print("\nLast Backup Time:")
print(last_backup_time)

print("\nReport Generated At:")
print(datetime.now())