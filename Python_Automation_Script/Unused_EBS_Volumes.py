import boto3

ec2 = boto3.client("ec2")

volumes = ec2.describe_volumes(
    Filters=[
        {
            "Name": "status",
            "Values": ["available"]
        }
    ]
)

for volume in volumes["Volumes"]:

    volume_id = volume["VolumeId"]

    print(f"Deleting Unused Volume: {volume_id}")

    ec2.delete_volume(
        VolumeId=volume_id
    )