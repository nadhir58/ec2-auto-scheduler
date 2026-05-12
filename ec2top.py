import boto3
import os

def lambda_handler(event, context):
    ec2 = boto3.client("ec2", region_name="us-east-1")
    target_env = os.environ.get("TARGET_ENV", "dev")

    response = ec2.describe_instances(Filters=[
        {"Name": "tag:env",             "Values": [target_env]},
        {"Name": "instance-state-name", "Values": ["running"]}
    ])

    instance_ids = []
    for reservation in response["Reservations"]:
        for instance in reservation["Instances"]:
            instance_ids.append(instance["InstanceId"])

    ec2.stop_instances(InstanceIds=instance_ids)
    print("Stopped:", instance_ids)
