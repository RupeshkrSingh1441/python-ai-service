
import os
from functools import lru_cache

from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.storage.blob import (
    BlobServiceClient,
    ContentSettings
)

load_dotenv()

ACCOUNT_URL = os.getenv("AZURE_STORAGE_ACCOUNT_URL")
CONTAINER_NAME = os.getenv("AZURE_STORAGE_CONTAINER_NAME")


@lru_cache(maxsize=1)
def get_container_client():

    if not ACCOUNT_URL or not CONTAINER_NAME:
        raise ValueError(
            "Azure Blob Storage configuration is missing"
        )

    credential = DefaultAzureCredential()

    blob_service_client = BlobServiceClient(
        account_url=ACCOUNT_URL,
        credential=credential
    )

    return blob_service_client.get_container_client(
        CONTAINER_NAME
    )


def check_container_connection():

    container_client = get_container_client()

    properties = container_client.get_container_properties()

    return {
        "connected": True,
        "container": CONTAINER_NAME,
        "last_modified": properties.last_modified
    }


def upload_blob(
    blob_name: str,
    file_data: bytes,
    content_type: str = "application/pdf"
):

    container_client = get_container_client()

    blob_client = container_client.get_blob_client(
        blob_name
    )

    blob_client.upload_blob(
        file_data,
        overwrite=False,
        content_settings=ContentSettings(
            content_type=content_type
        )
    )

    return {
        "blob_name": blob_name,
        "container": CONTAINER_NAME,
        "url": blob_client.url
    }


def download_blob(blob_name: str) -> bytes:

    container_client = get_container_client()

    blob_client = container_client.get_blob_client(
        blob_name
    )

    download_stream = blob_client.download_blob()

    return download_stream.readall()


def delete_blob(blob_name: str):

    container_client = get_container_client()

    blob_client = container_client.get_blob_client(
        blob_name
    )

    blob_client.delete_blob()

    return True
