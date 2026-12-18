import os
from getpass import getpass

import requests

AUTH_URL = "https://web.socem.plymouth.ac.uk/COMP2001/auth/api/users"


def main():
    email = os.getenv("AUTH_EMAIL") or input("Email: ").strip()
    password = os.getenv("AUTH_PASSWORD") or getpass("Password: ")

    credentials = {
        "email": email,
        "password": password,
    }

    try:
        response = requests.post(AUTH_URL, json=credentials, timeout=15)
    except requests.RequestException as error:
        print(f"Authentication request failed: {error}")
        return

    if response.status_code == 200:
        try:
            json_response = response.json()
            print("Authenticated successfully:", json_response)
        except requests.JSONDecodeError:
            print("Response is not valid JSON. Raw response content:")
            print(response.text)
    else:
        print(f"Authentication failed with status code {response.status_code}")
        print("Response content:", response.text)


if __name__ == "__main__":
    main()
