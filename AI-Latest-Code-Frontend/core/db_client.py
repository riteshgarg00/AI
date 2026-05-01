import chromadb

class DatabaseClient:
    def __init__(self, collection_name="documents", db_path="./chromadb"):
        
        self.collection_name = collection_name
        self.db_path = db_path

    def _get_collection(self):
        client = chromadb.PersistentClient(path=self.db_path)
        return client.get_or_create_collection(self.collection_name)

    def add(self, ids, documents, embeddings, metadatas):
        collection = self._get_collection()
        return collection.add(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas
        )

    def query(self, query_embeddings, n_results=5):
        collection = self._get_collection()
        return collection.query(
            query_embeddings=query_embeddings,
            n_results=n_results
        )

    def delete_by_path(self, path):
        collection = self._get_collection()
        return collection.delete(where={"path": path})

    def delete_by_ids(self, ids):
        collection = self._get_collection()
        return collection.delete(ids=ids)

    def get_all(self):
        collection = self._get_collection()
        return collection.get()