import requests
from api.client import VitruviClient
from core.filename_parser import extract_structure_id

client = VitruviClient()

def upload_file(path):
    structure_id = extract_structure_id(path.name)
    if not structure_id:
        return {"status": "failed", "reason": "no_structure_id"}

    search = client.search_design_elements(structure_id)
    results = search.get("results", [])
    if not results:
        return {"status": "failed", "reason": "not_found"}

    design_id = results[0]["id"]

    presigned = client.get_presigned(path.name)
    upload_url = presigned.get("url")

    if not upload_url:
        return {"status": "failed", "reason": "no_presigned"}

    with open(path, "rb") as f:
        r = requests.put(upload_url, data=f)

    if r.status_code not in (200, 201):
        return {"status": "failed", "reason": "upload_failed"}

    payload = {
        "content_type_id": 5,
        "object_id": design_id,
        "file_name": path.name
    }

    client.upload_entity_file(payload)

    return {"status": "uploaded"}
