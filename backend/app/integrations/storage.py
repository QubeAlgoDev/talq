"""S3/R2 object storage integration — audio uploads and signed URLs."""

from __future__ import annotations

import tempfile
import uuid
from datetime import timedelta
from pathlib import Path

import boto3
from botocore.config import Config as BotoConfig

from app.config import settings


def _get_s3_client():
    return boto3.client(
        "s3",
        endpoint_url=settings.s3_endpoint_url or None,
        aws_access_key_id=settings.s3_access_key_id,
        aws_secret_access_key=settings.s3_secret_access_key,
        config=BotoConfig(signature_version="s3v4"),
    )


def generate_upload_url(take_id: uuid.UUID, content_type: str = "audio/webm") -> tuple[str, str]:
    """Generate a presigned upload URL for audio.

    Returns (presigned_url, s3_key).
    """
    s3_key = f"takes/{take_id}/audio.webm"
    client = _get_s3_client()

    url = client.generate_presigned_url(
        "put_object",
        Params={
            "Bucket": settings.s3_bucket_name,
            "Key": s3_key,
            "ContentType": content_type,
        },
        ExpiresIn=3600,
    )
    return url, s3_key


def generate_download_url(s3_key: str, expires_in: int = 3600) -> str:
    """Generate a 1-hour presigned download URL for audio."""
    client = _get_s3_client()
    return client.generate_presigned_url(
        "get_object",
        Params={
            "Bucket": settings.s3_bucket_name,
            "Key": s3_key,
        },
        ExpiresIn=expires_in,
    )


async def download_audio_to_tempfile(s3_key: str | None) -> str:
    """Download audio from S3 to a temp file. Returns the temp file path."""
    if not s3_key:
        raise ValueError("No audio S3 key provided")

    client = _get_s3_client()
    tmp = tempfile.NamedTemporaryFile(suffix=".webm", delete=False)
    client.download_file(settings.s3_bucket_name, s3_key, tmp.name)
    return tmp.name
