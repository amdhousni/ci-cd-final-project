"""
Account Service Test Suite

Test cases can be run with the following:
  nosetests -v --with-spec --spec-color
  coverage report -m
"""
import unittest
from service import app
from service.common import status  # HTTP Status Codes
from service.models import Account, AccountCollection, DataValidationError


ACCOUNT = {
    "name": "John Doe",
    "email": "john.doe@example.com",
    "phone_number": "555-1212",
    "address": "123 Main Street, Springfield",
}


######################################################################
#  M O D E L   T E S T   C A S E S
######################################################################
class AccountModelTest(unittest.TestCase):
    """Account Model Tests"""

    def setUp(self):
        AccountCollection.reset()

    def test_create_an_account(self):
        """It should Create an account and assert that it exists"""
        account = Account(**ACCOUNT)
        self.assertEqual(account.name, "John Doe")
        self.assertIsNone(account.id)

    def test_add_an_account(self):
        """It should Add an account to the collection"""
        account = Account(**ACCOUNT)
        account.create()
        self.assertIsNotNone(account.id)
        self.assertEqual(len(AccountCollection.all()), 1)

    def test_read_an_account(self):
        """It should Read an account from the collection"""
        account = Account(**ACCOUNT).create()
        found = AccountCollection.find(account.id)
        self.assertEqual(found.email, ACCOUNT["email"])

    def test_update_an_account(self):
        """It should Update an account in the collection"""
        account = Account(**ACCOUNT).create()
        account.address = "456 Oak Avenue"
        account.update()
        self.assertEqual(AccountCollection.find(account.id).address, "456 Oak Avenue")

    def test_delete_an_account(self):
        """It should Delete an account from the collection"""
        account = Account(**ACCOUNT).create()
        account.delete()
        self.assertIsNone(AccountCollection.find(account.id))

    def test_deserialize_bad_payload(self):
        """It should not Deserialize a bad payload"""
        account = Account()
        self.assertRaises(DataValidationError, account.deserialize, None)
        self.assertRaises(DataValidationError, account.deserialize, {"name": 42})


######################################################################
#  R E S T   A P I   T E S T   C A S E S
######################################################################
class AccountServiceTest(unittest.TestCase):
    """Account Service Tests"""

    @classmethod
    def setUpClass(cls):
        """This runs once before the entire test suite"""
        app.testing = True

    def setUp(self):
        """This runs before each test"""
        AccountCollection.reset()
        self.client = app.test_client()

    def test_index(self):
        """It should call the index call"""
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        data = resp.get_json()
        self.assertEqual(data["name"], "Account REST API Service")
        self.assertEqual(data["version"], "1.0")

    def test_health(self):
        """It should be healthy"""
        resp = self.client.get("/health")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.get_json()["status"], "OK")

    def test_security_headers(self):
        """It should return the Talisman security headers"""
        resp = self.client.get("/health")
        self.assertEqual(resp.headers.get("X-Frame-Options"), "DENY")
        self.assertEqual(resp.headers.get("X-Content-Type-Options"), "nosniff")

    def test_cors_policy(self):
        """It should allow the storefront origin through CORS"""
        resp = self.client.get("/health", headers={"Origin": "http://localhost:3000"})
        allowed = resp.headers.get("Access-Control-Allow-Origin")
        self.assertIn(allowed, ["*", "http://localhost:3000"])

    def test_create_account(self):
        """It should Create a new account"""
        resp = self.client.post("/accounts", json=ACCOUNT)
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        data = resp.get_json()
        self.assertEqual(data["name"], ACCOUNT["name"])
        self.assertIsNotNone(data["id"])
        self.assertIn(str(data["id"]), resp.headers.get("Location"))

    def test_create_account_bad_payload(self):
        """It should not Create an account from a non-object payload"""
        resp = self.client.post("/accounts", json=["not", "an", "account"])
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)

    def test_list_accounts(self):
        """It should List all accounts"""
        resp = self.client.get("/accounts")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp.get_json()), 0)
        self.client.post("/accounts", json=ACCOUNT)
        resp = self.client.get("/accounts")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp.get_json()), 1)

    def test_read_account(self):
        """It should Read an account"""
        account = self.client.post("/accounts", json=ACCOUNT).get_json()
        resp = self.client.get(f"/accounts/{account['id']}")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.get_json()["email"], ACCOUNT["email"])

    def test_read_missing_account(self):
        """It should not Read an account that is missing"""
        resp = self.client.get("/accounts/0")
        self.assertEqual(resp.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_account(self):
        """It should Update an account"""
        account = self.client.post("/accounts", json=ACCOUNT).get_json()
        account["address"] = "456 Oak Avenue"
        resp = self.client.put(f"/accounts/{account['id']}", json=account)
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.get_json()["address"], "456 Oak Avenue")

    def test_update_missing_account(self):
        """It should not Update an account that is missing"""
        resp = self.client.put("/accounts/0", json=ACCOUNT)
        self.assertEqual(resp.status_code, status.HTTP_404_NOT_FOUND)

    def test_delete_account(self):
        """It should Delete an account"""
        account = self.client.post("/accounts", json=ACCOUNT).get_json()
        resp = self.client.delete(f"/accounts/{account['id']}")
        self.assertEqual(resp.status_code, status.HTTP_204_NO_CONTENT)
        resp = self.client.delete(f"/accounts/{account['id']}")
        self.assertEqual(resp.status_code, status.HTTP_204_NO_CONTENT)
        resp = self.client.get(f"/accounts/{account['id']}")
        self.assertEqual(resp.status_code, status.HTTP_404_NOT_FOUND)
