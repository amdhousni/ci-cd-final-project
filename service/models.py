"""
Models for Account

Models
------
Account - a single account record
AccountCollection - the in-memory store of accounts
"""
from datetime import datetime


class DataValidationError(Exception):
    """Raised when a model fails validation"""


class Account:
    """Represents a single Account

    Deriving from dict keeps the model JSON-serializable while still
    providing explicit attribute access and validation.
    """

    # pylint: disable=too-many-instance-attributes
    def __init__(self, name=None, email=None, phone_number=None, address=None):
        self.id = None
        self.name = name
        self.email = email
        self.phone_number = phone_number
        self.address = address
        self.date_joined = datetime.utcnow().isoformat()

    def __repr__(self):
        return f"<Account {self.name} id=[{self.id}]>"

    def serialize(self):
        """Serializes an Account into a dictionary"""
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "phone_number": self.phone_number,
            "address": self.address,
            "date_joined": self.date_joined,
        }

    def deserialize(self, data):
        """Deserializes an Account from a dictionary"""
        if not isinstance(data, dict):
            raise DataValidationError("Invalid account: body must be a JSON object")

        for field in ("name", "email", "address"):
            if field in data and not isinstance(data[field], str):
                raise DataValidationError(f"Invalid account: '{field}' must be a string")

        self.name = data.get("name", self.name)
        self.email = data.get("email", self.email)
        self.phone_number = data.get("phone_number", self.phone_number)
        self.address = data.get("address", self.address)
        return self

    def create(self):
        """Adds this account to the collection and assigns its id"""
        self.id = AccountCollection.next_id()
        AccountCollection.data[self.id] = self
        return self

    def update(self):
        """Updates this account in the collection"""
        if self.id is None or self.id not in AccountCollection.data:
            raise DataValidationError(f"Account with id [{self.id}] does not exist")
        AccountCollection.data[self.id] = self
        return self

    def delete(self):
        """Removes this account from the collection"""
        if self.id in AccountCollection.data:
            del AccountCollection.data[self.id]
        return self


class AccountCollection:
    """Collection of Accounts held in memory"""

    data = {}
    _next_id = 0

    @classmethod
    def next_id(cls):
        """Returns the next available id"""
        cls._next_id += 1
        return cls._next_id

    @classmethod
    def all(cls):
        """Returns all accounts"""
        return list(cls.data.values())

    @classmethod
    def find(cls, account_id):
        """Finds an account by id, returns None when missing"""
        return cls.data.get(account_id)

    @classmethod
    def find_by_name(cls, name):
        """Finds the first account with the given name"""
        for account in cls.data.values():
            if account.name == name:
                return account
        return None

    @classmethod
    def reset(cls):
        """Clears the collection (used by the tests)"""
        cls.data = {}
        cls._next_id = 0
