from db import get_db
from google.cloud import firestore_v1

def get_project_collection_ref() -> firestore_v1.AsyncCollectionReference:
    db = get_db()
    collection_ref = db.collection("projects")
    return collection_ref


def get_project_doc_ref(project_name: str) -> firestore_v1.AsyncDocumentReference:
    collection_ref = get_project_collection_ref()
    doc_ref = collection_ref.document(project_name)
    return doc_ref


async def create_project(name: str):
    doc_ref = get_project_doc_ref(name)
    await doc_ref.create({
        "name": name,
        "version": 1,
        "secrets": {},
        "created_at": firestore_v1.SERVER_TIMESTAMP,
        "modified_at": firestore_v1.SERVER_TIMESTAMP
    })


async def list_projects():
    collection_ref = get_project_collection_ref()
    projects = await collection_ref.get()
    project_names = [snapshot.id for snapshot in projects]
    return project_names


async def delete_project(name: str):
    doc_ref = get_project_doc_ref(name)
    await doc_ref.delete()


async def create_secret(project_name: str, key: str, value: str):
    doc_ref = get_project_doc_ref(project_name)
    
    @firestore_v1.transactional
    async def add_secret_if_absent(transaction, doc_ref, secret_key, secret_value):
        snapshot = await doc_ref.get()

        if not snapshot.exists:
            raise KeyError(f"Project {project_name} does not exist")
    
        data = snapshot.to_dict()
        project_secrets = data.get("secrets", {})

        if project_secrets.get(secret_key, {}):
            raise ValueError(f"Key '{secret_key}' already exists in '{project_name}")

        secret = {
            "value": secret_value,
            "version": 1,
            "created_at": firestore_v1.SERVER_TIMESTAMP,
            "modified_at": firestore_v1.SERVER_TIMESTAMP
        }

        project_secrets[key] = secret
        data["secrets"] = project_secrets

        transaction.set(doc_ref, data)

    db = get_db()
    transaction = db.transaction()
    await add_secret_if_absent(transaction, doc_ref, key, value)


async def get_secret(project_name: str, key: str):
    doc_ref = get_project_doc_ref(project_name)
    snapshot = await doc_ref.get()

    if not snapshot.exists:
        raise KeyError(f"Project {project_name} does not exist")
    
    data = snapshot.to_dict()
    project_secrets = data["secrets"]
    return project_secrets.get(key, {})


async def get_all_secrets(project_name: str):
    doc_ref = get_project_doc_ref(project_name)
    snapshot = await doc_ref.get()

    if not snapshot.exists:
        raise KeyError(f"Project {project_name} does not exist")
    
    data = snapshot.to_dict()
    project_secrets = data["secrets"]

    return project_secrets


async def update_secret(project_name: str, key: str, value: str):
    doc_ref = get_project_doc_ref(project_name)
    
    @firestore_v1.transactional
    async def add_secret_if_absent(transaction, doc_ref, secret_key, secret_value):
        snapshot = await doc_ref.get()

        if not snapshot.exists:
            raise KeyError(f"Project {project_name} does not exist")
    
        data = snapshot.to_dict()
        project_secrets = data.get("secrets", {})

        if not project_secrets.get(secret_key, {}):
            raise ValueError(f"Key '{secret_key}' already exists in '{project_name}")

        secret = {
            "value": secret_value,
            "version": 1,
            "created_at": firestore_v1.SERVER_TIMESTAMP,
            "modified_at": firestore_v1.SERVER_TIMESTAMP
        }

        project_secrets[key] = secret
        data["secrets"] = project_secrets

        transaction.set(doc_ref, data)

    db = get_db()
    transaction = db.transaction()
    await add_secret_if_absent(transaction, doc_ref, key, value)
    
