"""
Account Service

Paths:
------
GET / - returns the service name and version
GET /health - returns the health status
GET /accounts - returns a list of all accounts
POST /accounts - creates a new account
GET /accounts/{id} - returns a single account
PUT /accounts/{id} - updates a single account
DELETE /accounts/{id} - deletes a single account
"""
from flask import jsonify, request, url_for, abort
from service import app
from service.common import status
from service.models import Account, AccountCollection, DataValidationError


############################################################
# Health Endpoint
############################################################
@app.route("/health")
def health():
    """Health Status"""
    return jsonify(dict(status="OK")), status.HTTP_200_OK


############################################################
# Index page
############################################################
@app.route("/")
def index():
    """Returns information about the service"""
    app.logger.info("Request for Base URL")
    return jsonify(name="Account REST API Service", version="1.0")


############################################################
# List accounts
############################################################
@app.route("/accounts", methods=["GET"])
def list_accounts():
    """Returns all of the accounts"""
    app.logger.info("Request to list all accounts...")
    accounts = [account.serialize() for account in AccountCollection.all()]
    return jsonify(accounts), status.HTTP_200_OK


############################################################
# Create an account
############################################################
@app.route("/accounts", methods=["POST"])
def create_accounts():
    """Creates a new account"""
    app.logger.info("Request to create an account...")
    account = Account()
    try:
        account.deserialize(request.get_json())
    except DataValidationError as error:
        abort(status.HTTP_400_BAD_REQUEST, str(error))

    account.create()
    location_url = url_for("read_accounts", account_id=account.id, _external=True)
    return account.serialize(), status.HTTP_201_CREATED, {"Location": location_url}


############################################################
# Read an account
############################################################
@app.route("/accounts/<int:account_id>", methods=["GET"])
def read_accounts(account_id):
    """Reads a single account"""
    app.logger.info("Request to read account with id [%s]...", account_id)
    account = AccountCollection.find(account_id)
    if not account:
        abort(status.HTTP_404_NOT_FOUND, f"Account with id [{account_id}] was not found")
    return account.serialize(), status.HTTP_200_OK


############################################################
# Update an account
############################################################
@app.route("/accounts/<int:account_id>", methods=["PUT"])
def update_accounts(account_id):
    """Updates an existing account"""
    app.logger.info("Request to update account with id [%s]...", account_id)
    account = AccountCollection.find(account_id)
    if not account:
        abort(status.HTTP_404_NOT_FOUND, f"Account with id [{account_id}] was not found")

    try:
        account.deserialize(request.get_json())
    except DataValidationError as error:
        abort(status.HTTP_400_BAD_REQUEST, str(error))

    account.update()
    return account.serialize(), status.HTTP_200_OK


############################################################
# Delete an account
############################################################
@app.route("/accounts/<int:account_id>", methods=["DELETE"])
def delete_accounts(account_id):
    """Deletes an account; deleting a missing account is a no-op"""
    app.logger.info("Request to delete account with id [%s]...", account_id)
    account = AccountCollection.find(account_id)
    if account:
        account.delete()
    return "", status.HTTP_204_NO_CONTENT
