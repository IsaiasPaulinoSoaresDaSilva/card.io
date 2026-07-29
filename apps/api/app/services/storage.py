"""S3/MinIO object storage wrapper for DICOM files and derived artifacts."""
from __future__ import annotations

import io

import boto3
from botocore.client import Config
from botocore.exceptions import ClientError

from app.core.config import settings


def _make_client(endpoint_url: str | None):
    return boto3.client(
        "s3",
        endpoint_url=endpoint_url,
        aws_access_key_id=settings.s3_access_key,
        aws_secret_access_key=settings.s3_secret_key,
        region_name=settings.s3_region,
        config=Config(signature_version="s3v4"),
    )


def get_client():
    """Client for server-side operations (uses the internal Docker endpoint)."""
    return _make_client(settings.s3_endpoint_url)


def get_public_client():
    """Client used only to sign presigned URLs reachable from the browser."""
    return _make_client(settings.s3_public_endpoint_url)


def ensure_buckets() -> None:
    """Create required buckets if they do not exist. Safe to call repeatedly."""
    client = get_client()
    for bucket in (settings.s3_bucket_dicom, settings.s3_bucket_thumbnails):
        try:
            client.head_bucket(Bucket=bucket)
        except ClientError:
            client.create_bucket(Bucket=bucket)


def put_object(bucket: str, key: str, data: bytes, content_type: str) -> str:
    get_client().put_object(
        Bucket=bucket, Key=key, Body=data, ContentType=content_type
    )
    return key


def get_object(bucket: str, key: str) -> bytes:
    resp = get_client().get_object(Bucket=bucket, Key=key)
    return resp["Body"].read()


def get_object_stream(bucket: str, key: str) -> io.BytesIO:
    return io.BytesIO(get_object(bucket, key))


def presigned_url(bucket: str, key: str, expires: int = 3600) -> str:
    return get_public_client().generate_presigned_url(
        "get_object", Params={"Bucket": bucket, "Key": key}, ExpiresIn=expires
    )


def list_keys(bucket: str, prefix: str) -> list[str]:
    client = get_client()
    keys: list[str] = []
    paginator = client.get_paginator("list_objects_v2")
    for page in paginator.paginate(Bucket=bucket, Prefix=prefix):
        keys.extend(obj["Key"] for obj in page.get("Contents", []))
    return keys
