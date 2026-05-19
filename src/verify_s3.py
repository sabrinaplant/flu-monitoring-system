import boto3
import os
from dotenv import load_dotenv

load_dotenv()

s3 = boto3.client(
    's3',
    region_name=os.getenv('AWS_REGION'),
    aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
    aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY')
)

BUCKET_NAME = os.getenv('S3_BUCKET_NAME')

# listing everything in the bucket
response = s3.list_objects_v2(Bucket=BUCKET_NAME)

print(f"Files in s3://{BUCKET_NAME}:")
for obj in response['Contents']:
    size_kb = obj['Size'] / 1024
    print(f"  {obj['Key']} ({size_kb:.1f} KB)")

print(f"\nTotal files: {response['KeyCount']}")