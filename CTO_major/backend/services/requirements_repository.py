from datetime import datetime,timezone
from models.user import db
requirements_collection=db["requirements_analyses"]
def save_requirement_analysis(analysis,filename):
    document={
        "project_name":analysis["project_name"],
        "filename":filename,
        "functional_requirements":analysis["functional_requirements"],
        "non_functional_requirements":analysis["non_functional_requirements"],
        "timestamp":datetime.now(timezone.utc)
    }
    res=requirements_collection.insert_one(document)
    return str(res.inserted_id)