from flask import jsonify

def success_response(data=None, message="Operation successful", status_code=200):
    """Formats standardized success response."""
    payload = {
        "status": "success",
        "message": message
    }
    if data is not None:
        payload["data"] = data
    return jsonify(payload), status_code

def error_response(message="An error occurred", status_code=400, errors=None):
    """Formats standardized error response."""
    payload = {
        "status": "error",
        "message": message
    }
    if errors is not None:
        payload["errors"] = errors
    return jsonify(payload), status_code

class APIError(Exception):
    """Custom API Exception for domain validation and application errors."""
    def __init__(self, message, status_code=400, errors=None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.errors = errors
