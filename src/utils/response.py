def success_response(data=None, message="Success"):
    return {
        "success": True,
        "message": message,
        "mock_data": data
    }

def error_response(message="Error", status_code=500):
    return {
        "success": False,
        "message": message,
        "status_code": status_code
    }