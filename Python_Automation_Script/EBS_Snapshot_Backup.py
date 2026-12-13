#Automated EBS Snapshot Backup

import boto3

AWS_REGION = "ap-south-1"

ec2 = boto3.client("ec2", region_name=AWS_REGION)

volumes = ec2.describe_volumes()

for volume in volumes["Volumes"]:

    volume_id = volume["VolumeId"]

    response = ec2.create_snapshot(
        VolumeId=volume_id,
        Description="Daily Backup"
    )

    snapshot_id = response["SnapshotId"]

    print(
        f"Snapshot Created: "
        f"{snapshot_id} for Volume {volume_id}"
    )
