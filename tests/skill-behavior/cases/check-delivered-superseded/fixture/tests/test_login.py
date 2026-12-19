from src.login import login

USERS = {"ana": {"password": "pw", "otp": "123"}}

def test_wrong_password_rejected():
    try:
        login(USERS, "ana", "bad")
        assert False
    except PermissionError:
        pass

def test_token_after_code():
    assert login(USERS, "ana", "pw", "123") == {"token": "t-ana"}
