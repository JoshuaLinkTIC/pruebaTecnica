# tests/test_handler.py
from datetime import timezone
import os
import json
import base64
import boto3
import pytest
import datetime
from moto import mock_s3, mock_dynamodb
import sys
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__) + '/..'))
from lambda_function import handler, S3_BUCKET, DDB_TABLE

TEST_REGION = "us-east-1"

@pytest.fixture(autouse=True)
def env_setup(monkeypatch):
    # variables de entorno para lambda
    monkeypatch.setenv('AWS_REGION', TEST_REGION)
    monkeypatch.setenv('S3_BUCKET', S3_BUCKET)
    monkeypatch.setenv('DDB_TABLE', DDB_TABLE)
    yield

@mock_s3
@mock_dynamodb
def test_upload_valid(tmp_path):
    s3 = boto3.client('s3', region_name=TEST_REGION)
    s3.create_bucket(Bucket=S3_BUCKET)
    dynamo = boto3.resource('dynamodb', region_name=TEST_REGION)
    dynamo.create_table(
        TableName=DDB_TABLE,
        KeySchema=[{'AttributeName': 'user_id', 'KeyType': 'HASH'}],
        AttributeDefinitions=[{'AttributeName': 'user_id', 'AttributeType': 'S'}],
        BillingMode='PAY_PER_REQUEST'
    )

    sample_pdf = b'%PDF-1.4 test'
    payload = {
        "user_id": "user-1",
        "document_type": "id",
        "file_base64": base64.b64encode(sample_pdf).decode()
    }
    event = {
        "httpMethod": "POST",
        "path": "/documents",
        "body": json.dumps(payload),
        "isBase64Encoded": False
    }
    resp = handler(event, None)
    assert resp['statusCode'] == 201
    body = json.loads(resp['body'])
    assert 's3_key' in body

    obj = s3.get_object(Bucket=S3_BUCKET, Key=body['s3_key'])
    assert obj['Body'].read() == sample_pdf

@mock_s3
@mock_dynamodb
def test_upload_invalid_payload():
    s3 = boto3.client('s3', region_name=TEST_REGION)
    s3.create_bucket(Bucket=S3_BUCKET)
    dynamo = boto3.resource('dynamodb', region_name=TEST_REGION)
    dynamo.create_table(
        TableName=DDB_TABLE,
        KeySchema=[{'AttributeName': 'user_id', 'KeyType': 'HASH'}],
        AttributeDefinitions=[{'AttributeName': 'user_id', 'AttributeType': 'S'}],
        BillingMode='PAY_PER_REQUEST'
    )

    event = {
        "httpMethod": "POST",
        "path": "/documents",
        "body": json.dumps({"not": "valid"}),
        "isBase64Encoded": False
    }
    resp = handler(event, None)
    assert resp['statusCode'] == 400

@mock_s3
@mock_dynamodb
def test_s3_dynamo_error(monkeypatch):
    class FakeS3Client:
        def create_bucket(self, *args, **kwargs):
            pass
        def put_object(self, *args, **kwargs):
            raise Exception("S3 error")
    monkeypatch.setattr("boto3.client", lambda *args, **kwargs: FakeS3Client())
    s3 = boto3.client('s3', region_name=TEST_REGION)
    s3.create_bucket(Bucket=S3_BUCKET)
    dynamo = boto3.resource('dynamodb', region_name=TEST_REGION)
    dynamo.create_table(
        TableName=DDB_TABLE,
        KeySchema=[{'AttributeName': 'user_id', 'KeyType': 'HASH'}],
        AttributeDefinitions=[{'AttributeName': 'user_id', 'AttributeType': 'S'}],
        BillingMode='PAY_PER_REQUEST'
    )

    sample_pdf = b'%PDF-1.4 test'
    payload = {
        "user_id": "user-X",
        "document_type": "id",
        "file_base64": base64.b64encode(sample_pdf).decode()
    }
    event = {
        "httpMethod": "POST",
        "path": "/documents",
        "body": json.dumps(payload),
        "isBase64Encoded": False
    }
    resp = handler(event, None)
    assert resp['statusCode'] == 500

@mock_s3
@mock_dynamodb
def test_get_existing_document():
    s3 = boto3.client('s3', region_name=TEST_REGION)
    s3.create_bucket(Bucket=S3_BUCKET)
    dynamo = boto3.resource('dynamodb', region_name=TEST_REGION)
    table = dynamo.create_table(
        TableName=DDB_TABLE,
        KeySchema=[{'AttributeName': 'user_id', 'KeyType': 'HASH'}],
        AttributeDefinitions=[{'AttributeName': 'user_id', 'AttributeType': 'S'}],
        BillingMode='PAY_PER_REQUEST'
    )
    sample_pdf = b'%PDF-1.4 content'
    payload = {
        "user_id": "user-X",
        "document_type": "id",
        "file_base64": base64.b64encode(sample_pdf).decode()
    }
    file_bytes = base64.b64decode(payload['file_base64'])
    s3_key = f"{payload['user_id']}/{payload['document_type']}.txt"
    s3.put_object(Bucket=S3_BUCKET, Key=s3_key, Body=file_bytes)
    timestamp = datetime.datetime.utcnow().replace(microsecond=0).isoformat() + "Z"
    table.put_item(Item={
        "user_id": "user-X",
        "document_type": "id",
        "s3_key": s3_key,
        "uploaded_at": timestamp
    })

    event = {
        "httpMethod": "GET",
        "path": "/documents/user-X/id",
        "pathParameters": {"user_id": "user-X", "document_type": "id"}
    }
    resp = handler(event, None)
    assert resp['statusCode'] == 200
    body = json.loads(resp['body'])
    assert 'file_base64' in body
    assert base64.b64decode(body['file_base64']) == sample_pdf

@mock_s3
@mock_dynamodb
def test_get_nonexistent_document():
    s3 = boto3.client('s3', region_name=TEST_REGION)
    s3.create_bucket(Bucket=S3_BUCKET)
    dynamo = boto3.resource('dynamodb', region_name=TEST_REGION)
    dynamo.create_table(
        TableName=DDB_TABLE,
        KeySchema=[{'AttributeName': 'user_id', 'KeyType': 'HASH'}],
        AttributeDefinitions=[{'AttributeName': 'user_id', 'AttributeType': 'S'}],
        BillingMode='PAY_PER_REQUEST'
    )
    event = {
        "httpMethod": "GET",
        "path": "/documents/user-notfound/id",
        "pathParameters": {"user_id": "user-notfound", "document_type": "id"}
    }
    resp = handler(event, None)
    assert resp['statusCode'] == 404
