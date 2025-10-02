# lambda_function.py
# Python 3.11
import os
import json
import logging
import boto3
import base64
from datetime import datetime, timezone
from botocore.exceptions import BotoCoreError, ClientError

S3_BUCKET = os.environ.get('S3_BUCKET', 'user-documents-bucket')
DDB_TABLE = os.environ.get('DDB_TABLE', 'user_documents')

logger = logging.getLogger()
logger.setLevel(logging.INFO)

def _now_iso():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()

def _response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body)
    }

def _validate_upload_payload(payload):
    if not isinstance(payload, dict):
        return False
    for key in ("user_id", "document_type", "file_base64"):
        if key not in payload or not payload[key]:
            return False
    return True

def handle_upload(event):
    s3 = boto3.client('s3', region_name=os.environ.get('AWS_REGION', 'us-east-1'))
    dynamo = boto3.resource('dynamodb', region_name=os.environ.get('AWS_REGION', 'us-east-1'))
    table = dynamo.Table(DDB_TABLE)
    try:
        payload = json.loads(event.get("body", "{}"))
        if not _validate_upload_payload(payload):
            return _response(400, {"error": "Invalid payload"})
        user_id = payload["user_id"]
        document_type = payload["document_type"]
        file_base64 = payload["file_base64"]
        s3_key = f"{user_id}/{document_type}.txt"
        file_bytes = base64.b64decode(file_base64)
        s3.put_object(Bucket=S3_BUCKET, Key=s3_key, Body=file_bytes)
        table.put_item(Item={
            "user_id": user_id,
            "document_type": document_type,
            "s3_key": s3_key,
            "uploaded_at": _now_iso()
        })
        return _response(201, {"message": "Document uploaded", "s3_key": s3_key})
    except Exception as e:
        logger.error(f"Upload error: {e}")
        return _response(500, {"error": str(e)})

def handle_get(event):
    s3 = boto3.client('s3', region_name=os.environ.get('AWS_REGION', 'us-east-1'))
    dynamo = boto3.resource('dynamodb', region_name=os.environ.get('AWS_REGION', 'us-east-1'))
    table = dynamo.Table(DDB_TABLE)
    try:
        params = event.get("queryStringParameters", {})
        user_id = params.get("user_id")
        document_type = params.get("document_type")
        if not user_id or not document_type:
            return _response(400, {"error": "Missing parameters"})
        resp = table.get_item(Key={"user_id": user_id, "document_type": document_type})
        if "Item" not in resp:
            return _response(404, {"error": "Document not found"})
        s3_key = resp["Item"].get("s3_key", f"{user_id}/{document_type}.txt")
        try:
            s3_obj = s3.get_object(Bucket=S3_BUCKET, Key=s3_key)
            file_bytes = s3_obj["Body"].read()
            file_base64 = base64.b64encode(file_bytes).decode()
        except Exception as e:
            logger.error(f"S3 get error: {e}")
            return _response(500, {"error": str(e)})
        return _response(200, {
            "user_id": user_id,
            "document_type": document_type,
            "file_base64": file_base64,
            "uploaded_at": resp["Item"]["uploaded_at"],
            "s3_key": s3_key
        })
    except Exception as e:
        logger.error(f"Get error: {e}")
        return _response(500, {"error": str(e)})

def handler(event, context):
    http_method = event.get("httpMethod")
    path = event.get("path", "")
    path_params = event.get("pathParameters", {})

    # POST /documents
    if http_method == "POST" and path == "/documents":
        return handle_upload(event)

    # GET /documents/{user_id}/{document_type}
    if http_method == "GET" and path.startswith("/documents/"):
        user_id = path_params.get("user_id")
        document_type = path_params.get("document_type")
        if not user_id or not document_type:
            parts = path.split("/")
            if len(parts) == 4:
                user_id = parts[2]
                document_type = parts[3]
        get_event = {
            "queryStringParameters": {
                "user_id": user_id,
                "document_type": document_type
            }
        }
        return handle_get(get_event)

    return _response(404, {"error": "Not found"})
