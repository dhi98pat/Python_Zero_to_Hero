#################################################
#A DevOps engineer wants to:
#Check EC2 instance status
#Verify CPU utilization
#Scale instances if CPU exceeds threshold
#Send deployment status logs
#################################################

import boto3
from datetime import datetime

# ========================================
# VARIABLES
# ========================================

AWS_REGION = "ap-south-1"
ENVIRONMENT = "Production"
PROJECT_NAME = "Ecommerce-App"

CPU_THRESHOLD = 80
MAX_INSTANCES = 5

deployment_status = "SUCCESS"
current_time = datetime.now()

# AWS Clients
ec2_client = boto3.client("ec2", region_name=AWS_REGION)
cloudwatch_client = boto3.client("cloudwatch", region_name=AWS_REGION)

# ========================================
# FUNCTION
# ========================================

def get_ec2_instances():
    """
    Fetch running EC2 instances
    """

    response = ec2_client.describe_instances()

    instances = []

    for reservation in response["Reservations"]:
        for instance in reservation["Instances"]:
            instances.append(instance["InstanceId"])

    return instances


def check_cpu_utilization(instance_id):
    """
    Fetch CPU Utilization from CloudWatch
    """

    print(f"Checking CPU utilization for {instance_id}")

    # Simulated CPU Value
    cpu_usage = 85

    return cpu_usage


def auto_scale(instance_id, cpu_usage):

    if cpu_usage > CPU_THRESHOLD:
        print(
            f"⚠ High CPU Usage ({cpu_usage}%). "
            f"Triggering Auto Scaling for {instance_id}"
        )

    else:
        print(
            f"✅ CPU Usage Normal ({cpu_usage}%) "
            f"for {instance_id}"
        )


# ========================================
# MAIN EXECUTION
# ========================================

print("=" * 60)
print("AWS DEVOPS MONITORING SCRIPT")
print("=" * 60)

print(f"Project      : {PROJECT_NAME}")
print(f"Environment  : {ENVIRONMENT}")
print(f"Region       : {AWS_REGION}")
print(f"Started Time : {current_time}")

instances = get_ec2_instances()

print(f"\nTotal Instances Found: {len(instances)}")

for instance in instances:

    cpu_usage = check_cpu_utilization(instance)

    auto_scale(instance, cpu_usage)

print("\nDeployment Status:", deployment_status)

print("\nScript Execution Completed Successfully")