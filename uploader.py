import os
import requests
from pathlib import Path


def upload_file(file_path: str, upload_url: str, field_name: str = "file", extra_data: dict = None, headers: dict = None) -> dict:
    """
    Uploads a file to a specified HTTP endpoint using multipart/form-data.

    Args:
        file_path (str): Path to the local file to upload.
        upload_url (str): The destination endpoint URL.
        field_name (str): The form field name expected by the server (default: 'file').
        extra_data (dict, optional): Additional form fields to send with the request.
        headers (dict, optional): Custom HTTP headers (e.g., Authorization tokens).

    Returns:
        dict: Status and response details from the server.
    """
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"The file '{file_path}' does not exist.")

    with path.open("rb") as f:
        files = {field_name: (path.name, f)}
        response = requests.post(
            upload_url,
            files=files,
            data=extra_data or {},
            headers=headers or {},
            timeout=30,
        )

    response.raise_for_status()
    try:
        body = response.json()
    except ValueError:
        body = response.text

    return {
        "status_code": response.status_code,
        "filename": path.name,
        "response": body,
    }


if __name__ == "__main__":
    # Example usage against httpbin.org test endpoint
    sample_file = "sample_upload.txt"
    with open(sample_file, "w", encoding="utf-8") as tmp:
        tmp.write("Hello! This is a test file upload.")

    try:
        result = upload_file(
            file_path=sample_file,
            upload_url="https://httpbin.org/post",
            extra_data={"description": "Sample test upload"},
        )
        print("Upload successful!")
        print(f"Status Code: {result['status_code']}")
        print(f"Uploaded File: {result['filename']}")
    except Exception as exc:
        print(f"Upload failed: {exc}")
    finally:
        if os.path.exists(sample_file):
            os.remove(sample_file)
