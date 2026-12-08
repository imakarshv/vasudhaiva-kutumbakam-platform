from getpass import getpass
from secrets import token_urlsafe
from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()

password = getpass("Enter your admin password: ")
confirm_password = getpass("Confirm your admin password: ")

if password != confirm_password:
    print("Passwords do not match.")
else:
    hashed_password = password_hash.hash(password)
    session_secret = token_urlsafe(32)

    print("\nYour credentials:")
    print(f"ADMIN_PASSWORD_HASH={hashed_password}")
    print(f"SESSION_SECRET={session_secret}")