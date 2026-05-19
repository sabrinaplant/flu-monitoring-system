import boto3
import os
from dotenv import load_dotenv

# loading the credentials from the .env file
load_dotenv()

# connecting to S3 using the credentials
s3 = boto3.client(
    's3',
    region_name=os.getenv('AWS_REGION'),
    aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
    aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY')
)

BUCKET_NAME = os.getenv('S3_BUCKET_NAME')

# list of files to upload
files_to_upload = [
    ('data/processed/merged_data.csv', 'data/merged_data.csv'),
    ('data/processed/flunet_cleaned.csv', 'data/flunet_cleaned.csv'),
    ('data/processed/weather_data.csv', 'data/weather_data.csv'),
    ('outputs/tables/risk_scores.csv', 'outputs/risk_scores.csv'),
    ('outputs/tables/forecast_results.csv', 'outputs/forecast_results.csv'),
]

# uploading each file
for local_path, s3_path in files_to_upload:
    try:
        s3.upload_file(local_path, BUCKET_NAME, s3_path)
        print(f"Uploaded {local_path} to s3://{BUCKET_NAME}/{s3_path}")
    except Exception as e:
        print(f"Failed to upload {local_path}: {e}")

print("\nAll uploads complete")