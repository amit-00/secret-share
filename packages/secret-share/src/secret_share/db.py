from google.cloud import firestore_v1

db: firestore_v1.AsyncClient | None

def get_db():
    global db
    if db:
        return db
    
    db = firestore_v1.AsyncClient()
    return db