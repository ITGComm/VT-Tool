import requests
from core.config import load_config

cfg = load_config()

class VitruviClient:
    def __init__(self):
        self.base = cfg["base_url"]
        self.token = cfg["token"]
        self.headers = {"Authorization": f"Bearer {self.token}"}

    def search_design_elements(self, q):
        url = f"{self.base}/api/v2/engineering/list_design_elements"
        return requests.get(url, params={"search": q}, headers=self.headers).json()

    def get_presigned(self, file_name, file_type="image/png"):
        url = f"{self.base}/api/v1/presigned_urls/"
        return requests.get(url, params={
            "file_name": file_name,
            "file_type": file_type,
            "content_type": 5
        }, headers=self.headers).json()

    def upload_entity_file(self, payload):
        url = f"{self.base}/api/v1/entity_files/"
        return requests.post(url, json=payload, headers=self.headers).json()
