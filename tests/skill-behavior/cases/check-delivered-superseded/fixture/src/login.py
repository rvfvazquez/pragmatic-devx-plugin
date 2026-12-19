def login(users, name, password, code=None):
    user = users.get(name)
    if user is None or user["password"] != password:
        raise PermissionError("authentication error")
    if code != user["otp"]:
        return {"status": "otp_required"}
    return {"token": "t-" + name}
