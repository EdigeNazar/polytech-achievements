def normalize_login_username(username):
    username = (username or '').strip()
    if '\\' in username:
        username = username.rsplit('\\', 1)[-1]
    if '@' in username:
        username = username.split('@', 1)[0]
    return username.lower()
