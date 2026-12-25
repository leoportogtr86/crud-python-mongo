import os
import unittest
import uuid
from bson import BSON
from pymongo import MongoClient


class DriverTest(unittest.TestCase):
    def test_bson_roundtrip(self):
        document = {"titulo": "Exemplo sintético", "ano": 2026}
        self.assertEqual(BSON.encode(document).decode(), document)

    @unittest.skipUnless(os.environ.get("MONGO_TEST_DISPOSABLE") == "1", "requer MongoDB descartável")
    def test_crud_local(self):
        # Executar exclusivamente com o serviço MongoDB descartável do CI.
        client = MongoClient("mongodb://127.0.0.1:27017/", serverSelectionTimeoutMS=5000)
        db_name = "audit_test_" + uuid.uuid4().hex
        try:
            collection = client[db_name]["synthetic"]
            inserted = collection.insert_one({"titulo": "Exemplo sintético", "ano": 2026})
            self.assertEqual(collection.find_one({"_id": inserted.inserted_id})["ano"], 2026)
            self.assertEqual(collection.update_one({"_id": inserted.inserted_id}, {"$set": {"ano": 2027}}).modified_count, 1)
            self.assertEqual(collection.delete_one({"_id": inserted.inserted_id}).deleted_count, 1)
            self.assertEqual(collection.count_documents({}), 0)
        finally:
            client.drop_database(db_name)
            client.close()


if __name__ == "__main__":
    unittest.main()
