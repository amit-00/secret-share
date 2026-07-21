from google.cloud import firestore_v1

db: firestore_v1.AsyncClient | None

def get_db():
    if db:
        return db
    
    global db
    db = firestore_v1.AsyncClient()
    return db