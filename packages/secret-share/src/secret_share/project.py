from .user import get_user_ref
from google.cloud import firestore_v1


def get_project_collection_ref(user_id: str) -> firestore_v1.AsyncCollectionReference:
    user_ref = get_user_ref(user_id)
    collection_ref = user_ref.collection("projects")
    return collection_ref


def get_project_ref(user_id: str, project_name: str) -> firestore_v1.AsyncDocumentReference:
    collection_ref = get_project_collection_ref(user_id)
    doc_ref = collection_ref.document(project_name)
    return doc_ref


async def create_project(user_id: str, name: str):
    doc_ref = get_project_ref(user_id, name)
    await doc_ref.create({
        "name": name,
        "version": 1,
        "secrets": {},
        "created_at": firestore_v1.SERVER_TIMESTAMP,
        "modified_at": firestore_v1.SERVER_TIMESTAMP
    })
    await log_change(user_id, name, "project_created", {"name": name})


async def list_projects(user_id: str):
    collection_ref = get_project_collection_ref(user_id)
    projects = await collection_ref.get()
    project_names = [snapshot.id for snapshot in projects]
    return project_names


async def update_project(user_id: str, project_name: str, **fields):
    doc_ref = get_project_ref(user_id, project_name)
    snapshot = await doc_ref.get()

    if not snapshot.exists:
        raise KeyError(f"Project {project_name} does not exist")

    changed_fields = sorted(fields.keys())
    fields["modified_at"] = firestore_v1.SERVER_TIMESTAMP
    await doc_ref.update(fields)
    await log_change(user_id, project_name, "project_updated", {"fields": changed_fields})


async def delete_project(user_id: str, project_name: str):
    doc_ref = get_project_ref(user_id, project_name)
    await doc_ref.delete()
    await log_change(user_id, project_name, "project_deleted", {"name": project_name})


def get_changelog_collection_ref(user_id: str, project_name: str) -> firestore_v1.AsyncCollectionReference:
    project_ref = get_project_ref(user_id, project_name)
    collection_ref = project_ref.collection("changelog")
    return collection_ref


async def log_change(user_id: str, project_name: str, action: str, metadata: dict | None = None):
    collection_ref = get_changelog_collection_ref(user_id, project_name)
    await collection_ref.add({
        "action": action,
        "metadata": metadata or {},
        "created_at": firestore_v1.SERVER_TIMESTAMP,
    })


async def get_changelog(user_id: str, project_name: str):
    collection_ref = get_changelog_collection_ref(user_id, project_name)
    entries = await collection_ref.order_by("created_at").get()
    return [{**entry.to_dict(), "id": entry.id} for entry in entries]
