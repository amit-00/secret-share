from .db import get_db
from .project import get_project_ref, get_changelog_collection_ref
from google.cloud import firestore_v1


async def create_secret(user_id: str, project_name: str, key: str, value: bytes):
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


async def update_secret(user_id: str, project_name: str, key: str, value: bytes):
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
