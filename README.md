# AWS S3 Connection Check (Python)

এই folder টি যেকোনো Ubuntu machine থেকে `.env` credentials ব্যবহার করে AWS S3 connection check করার জন্য।

## Files

- `check_s3.py` - main Python script
- `requirements.txt` - required Python packages

## What This Script Checks

1. `.env` থেকে নিচের variables load হয় কিনা:
   - `AWS_ACCESS_KEY_ID`
   - `AWS_SECRET_ACCESS_KEY`
   - `AWS_REGION_NAME`
   - `AWS_STORAGE_BUCKET_NAME`
   - `AWS_LOCATION` (optional)
2. `head_bucket` call দিয়ে bucket reachable কিনা।
3. (default) write/read/delete permission test:
   - `put_object`
   - `head_object`
   - `delete_object`

## Run on Ubuntu

### 1) Enter folder

```bash
cd aws_connection_check
```

### 2) Create and activate virtual environment (recommended)

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3) Install dependencies

```bash
pip install -r requirements.txt
```

### 4) Run script

Project root এর `.env` ব্যবহার করতে:

```bash
python check_s3.py --env-file ../.env
```

যদি শুধুই bucket connectivity check করতে চাও (write/delete test ছাড়া):

```bash
python check_s3.py --env-file ../.env --skip-write-test
```

## Exit Codes

- `0` = সব ঠিক
- `2` = endpoint/region/network সমস্যা
- `3` = credentials সমস্যা
- `4` = AWS permission/client error
- `5` = unexpected error

## Common Failure Notes

- `EndpointConnectionError`:
  - সাধারণত region ভুল অথবা network blocked।
  - Example: `eu-east-1` সাধারণত valid S3 region না।
- `403 AccessDenied`:
  - key valid কিন্তু required IAM permission নাই।
- `404 Not Found`:
  - bucket নাম ভুল বা bucket exist করে না।
