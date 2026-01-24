import json
import os
import xml.etree.ElementTree as ET
from django.conf import settings
from datetime import date


DATA_DIR = os.path.join(settings.BASE_DIR, 'photo_metadata', 'files')

def save_to_file(data, format):
    os.makedirs(DATA_DIR, exist_ok=True)
    filename = f"{data['title']}.{format.lower()}"
    filepath = os.path.join(DATA_DIR, filename)

    if format.lower() == 'json':
        with open(filepath, 'w') as f:
            json.dump(
                {k: v.isoformat() if isinstance(v, date) else v for k, v in data.items()},
                f,
                indent=4
            )
    # elif format.lower() == 'xml':
    #     root = ET.Element('PhotoMetadata')
    #     for key, value in data.items():
    #         ET.SubElement(root, key).text = str(value)
    #     tree = ET.ElementTree(root)
    #     tree.write(filepath, encoding='utf-8', xml_declaration=True)

def validate_and_parse_file(filepath):
    if filepath.endswith('.json'):
        try:
            with open(filepath) as f:
                return json.load(f)
        except Exception:
            return None
    # elif filepath.endswith('.xml'):
    #     try:
    #         tree = ET.parse(filepath)
    #         root = tree.getroot()
    #         return {child.tag: child.text for child in root}
    #     except Exception:
    #         return None
    # return None
