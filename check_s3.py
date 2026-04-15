#!/usr/bin/env python3
import argparse
import os
import sys
from datetime import datetime, timezone

import boto3
from botocore.exceptions import ClientError, EndpointConnectionError, NoCredentialsError
from dotenv import load_dotenv


def load_environment(env_file: str) -> None:
    if not os.path.exists(env_file):
        print(f"[ERROR] .env file not found: {env_file}")
        sys.exit(1)
    load_dotenv(env_file)


def get_required_env(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        print(f"[ERROR] Missing required env var: {name}")
        sys.exit(1)
    return value


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Validate AWS S3 connectivity and permissions with .env credentials."
    )
    parser.add_argument(
        "--env-file",
        default=".env",
        help="Path to .env file (default: .env)",
    )
    parser.add_argument(
        "--skip-write-test",
        action="store_true",
        help="Skip put/head/delete object test (only checks head_bucket).",
    )
    args = parser.parse_args()

    load_environment(args.env_file)

    aws_access_key_id = get_required_env("AWS_ACCESS_KEY_ID")
    aws_secret_access_key = get_required_env("AWS_SECRET_ACCESS_KEY")
    aws_region_name = get_required_env("AWS_REGION_NAME")
    aws_storage_bucket_name = get_required_env("AWS_STORAGE_BUCKET_NAME")
    aws_location = os.getenv("AWS_LOCATION", "").strip().strip("/")

    print("=== Loaded AWS config ===")
    print(f"AWS_REGION_NAME={aws_region_name}")
    print(f"AWS_STORAGE_BUCKET_NAME={aws_storage_bucket_name}")
    print(f"AWS_LOCATION={aws_location or '(empty)'}")
    print("=========================")

    try:
        s3_client = boto3.client(
            "s3",
            aws_access_key_id=aws_access_key_id,
            aws_secret_access_key=aws_secret_access_key,
            region_name=aws_region_name,
        )

        # 1) Bucket connectivity and access
        s3_client.head_bucket(Bucket=aws_storage_bucket_name)
        print("[OK] head_bucket: bucket reachable and accessible.")

        # 2) Optional object write/read/delete check
        if not args.skip_write_test:
            timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            object_name = f"s3-connection-check-{timestamp}.txt"
            object_key = f"{aws_location}/{object_name}" if aws_location else object_name

            s3_client.put_object(
                Bucket=aws_storage_bucket_name,
                Key=object_key,
                Body=b"AWS S3 connection test from Python script.",
                ContentType="text/plain",
            )
            print(f"[OK] put_object: uploaded test file: {object_key}")

            s3_client.head_object(Bucket=aws_storage_bucket_name, Key=object_key)
            print("[OK] head_object: uploaded test file is readable.")

            s3_client.delete_object(Bucket=aws_storage_bucket_name, Key=object_key)
            print("[OK] delete_object: test file cleaned up.")

        print("\nFINAL RESULT: AWS S3 connection is working.")
        sys.exit(0)

    except EndpointConnectionError as exc:
        print(f"[ERROR] Endpoint connection failed: {exc}")
        print(
            "Hint: AWS_REGION_NAME may be wrong, bucket endpoint may be invalid, or network access is blocked."
        )
        sys.exit(2)
    except NoCredentialsError:
        print("[ERROR] AWS credentials are missing or invalid.")
        sys.exit(3)
    except ClientError as exc:
        error_code = exc.response.get("Error", {}).get("Code", "Unknown")
        error_message = exc.response.get("Error", {}).get("Message", str(exc))
        print(f"[ERROR] AWS ClientError: {error_code} - {error_message}")
        sys.exit(4)
    except Exception as exc:  # pylint: disable=broad-except
        print(f"[ERROR] Unexpected error: {type(exc).__name__}: {exc}")
        sys.exit(5)


if __name__ == "__main__":
    main()
