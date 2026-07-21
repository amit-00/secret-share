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
