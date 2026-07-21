from .db import get_db
from google.cloud import firestore_v1


def get_user_collection_ref() -> firestore_v1.AsyncCollectionReference:
    db = get_db()
    collection_ref = db.collection("users")
    return collection_ref


def get_user_ref(user_id: str) -> firestore_v1.AsyncDocumentReference:
    collection_ref = get_user_collection_ref()
    doc_ref = collection_ref.document(user_id)
    return doc_ref


async def get_user_by_id(user_id: str):
    user_ref = get_user_ref(user_id)
    snapshot = await user_ref.get()

    if not snapshot.exists:
        raise KeyError(f"User with id {user_id} does not exist")

    data = snapshot.to_dict()
    return data


async def create_user(user_id: str, first_name: str, last_name: str):
    doc_ref = get_user_ref(user_id)
    await doc_ref.create({
        "id": user_id,
        "first_name": first_name,
        "last_name": last_name,
        "created_at": firestore_v1.SERVER_TIMESTAMP,
    })


async def update_user(user_id: str, **fields):
    doc_ref = get_user_ref(user_id)
    snapshot = await doc_ref.get()

    if not snapshot.exists:
        raise KeyError(f"User with id {user_id} does not exist")

    await doc_ref.update(fields)


async def delete_user(user_id: str):
    doc_ref = get_user_ref(user_id)
    await doc_ref.delete()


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


async def create_secret(user_id: str, project_name: str, key: str, value: str):
    doc_ref = get_project_ref(user_id, project_name)
    changelog_ref = get_changelog_collection_ref(user_id, project_name)

    @firestore_v1.transactional
    async def add_secret_if_absent(transaction, doc_ref, secret_key, secret_value):
        snapshot = await doc_ref.get()

        if not snapshot.exists:
            raise KeyError(f"Project {project_name} does not exist")

        data = snapshot.to_dict()
        project_secrets = data.get("secrets", {})

        if project_secrets.get(secret_key, {}):
            raise ValueError(f"Key '{secret_key}' already exists in '{project_name}'")

        secret = {
            "value": secret_value,
            "version": 1,
            "created_at": firestore_v1.SERVER_TIMESTAMP,
            "modified_at": firestore_v1.SERVER_TIMESTAMP
        }

        project_secrets[secret_key] = secret
        data["secrets"] = project_secrets

        transaction.set(doc_ref, data)
        transaction.set(changelog_ref.document(), {
            "action": "secret_created",
            "metadata": {"key": secret_key, "version": secret["version"]},
            "created_at": firestore_v1.SERVER_TIMESTAMP,
        })

    db = get_db()
    transaction = db.transaction()
    await add_secret_if_absent(transaction, doc_ref, key, value)


async def get_secret(user_id: str, project_name: str, key: str):
    doc_ref = get_project_ref(user_id, project_name)
    snapshot = await doc_ref.get()

    if not snapshot.exists:
        raise KeyError(f"Project {project_name} does not exist")

    data = snapshot.to_dict()
    project_secrets = data["secrets"]
    return project_secrets.get(key, {})


async def get_all_secrets(user_id: str, project_name: str):
    doc_ref = get_project_ref(user_id, project_name)
    snapshot = await doc_ref.get()

    if not snapshot.exists:
        raise KeyError(f"Project {project_name} does not exist")

    data = snapshot.to_dict()
    project_secrets = data["secrets"]

    return project_secrets


async def update_secret(user_id: str, project_name: str, key: str, value: str):
    doc_ref = get_project_ref(user_id, project_name)
    changelog_ref = get_changelog_collection_ref(user_id, project_name)

    @firestore_v1.transactional
    async def update_secret_if_present(transaction, doc_ref, secret_key, secret_value):
        snapshot = await doc_ref.get()

        if not snapshot.exists:
            raise KeyError(f"Project {project_name} does not exist")

        data = snapshot.to_dict()
        project_secrets = data.get("secrets", {})
        existing_secret = project_secrets.get(secret_key)

        if not existing_secret:
            raise KeyError(f"Key '{secret_key}' does not exist in '{project_name}'")

        secret = {
            "value": secret_value,
            "version": existing_secret.get("version", 0) + 1,
            "created_at": existing_secret.get("created_at"),
            "modified_at": firestore_v1.SERVER_TIMESTAMP
        }

        project_secrets[secret_key] = secret
        data["secrets"] = project_secrets

        transaction.set(doc_ref, data)
        transaction.set(changelog_ref.document(), {
            "action": "secret_updated",
            "metadata": {"key": secret_key, "version": secret["version"]},
            "created_at": firestore_v1.SERVER_TIMESTAMP,
        })

    db = get_db()
    transaction = db.transaction()
    await update_secret_if_present(transaction, doc_ref, key, value)


async def delete_secret(user_id: str, project_name: str, key: str):
    doc_ref = get_project_ref(user_id, project_name)
    changelog_ref = get_changelog_collection_ref(user_id, project_name)

    @firestore_v1.transactional
    async def delete_secret_if_present(transaction, doc_ref, secret_key):
        snapshot = await doc_ref.get()

        if not snapshot.exists:
            raise KeyError(f"Project {project_name} does not exist")

        data = snapshot.to_dict()
        project_secrets = data.get("secrets", {})

        if secret_key not in project_secrets:
            raise KeyError(f"Key '{secret_key}' does not exist in '{project_name}'")

        del project_secrets[secret_key]
        data["secrets"] = project_secrets

        transaction.set(doc_ref, data)
        transaction.set(changelog_ref.document(), {
            "action": "secret_deleted",
            "metadata": {"key": secret_key},
            "created_at": firestore_v1.SERVER_TIMESTAMP,
        })

    db = get_db()
    transaction = db.transaction()
    await delete_secret_if_present(transaction, doc_ref, key)
