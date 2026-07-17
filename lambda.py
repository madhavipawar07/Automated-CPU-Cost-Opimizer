import boto3
from datetime import datetime, timedelta

ec2 = boto3.client("ec2")
cloudwatch = boto3.client("cloudwatch")

CPU_THRESHOLD = 5

def lambda_handler(event, context):

    print("Lambda Started")

    response = ec2.describe_instances(
        Filters=[
            {
                "Name": "instance-state-name",
                "Values": ["running"]
            }
        ]
    )

    for reservation in response["Reservations"]:
        for instance in reservation["Instances"]:

            instance_id = instance["InstanceId"]
            print(f"Checking {instance_id}")

            end = datetime.utcnow()
            start = end - timedelta(minutes=30)

            metrics = cloudwatch.get_metric_statistics(
                Namespace="AWS/EC2",
                MetricName="CPUUtilization",
                Dimensions=[
                    {
                        "Name": "InstanceId",
                        "Value": instance_id
                    }
                ],
                StartTime=start,
                EndTime=end,
                Period=300,
                Statistics=["Average"]
            )

            datapoints = metrics["Datapoints"]

            if not datapoints:
                print("No metrics found")
                continue

            avg_cpu = sum(d["Average"] for d in datapoints) / len(datapoints)

            print(f"Average CPU: {avg_cpu}")

            if avg_cpu < CPU_THRESHOLD:

                print(f"Stopping {instance_id}")

                ec2.stop_instances(
                    InstanceIds=[instance_id]
                )

                print("Instance stopped successfully")

            else:
                print("CPU is above threshold")

    return {
        "statusCode": 200,
        "body": "Completed"
    }