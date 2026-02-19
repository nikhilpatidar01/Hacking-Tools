import requests
import time

# ✅ Your GitHub username and token
USERNAME = "nikhilpatidar01"
TOKEN = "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"  # Replace with your real token

BASE_URL = "https://api.github.com"
HEADERS = {
    "Accept": "application/vnd.github+json",
    "Authorization": f"token {TOKEN}"
}

def get_paginated_users(url):
    users = []
    page = 1
    while True:
        response = requests.get(f"{url}?per_page=100&page={page}", headers=HEADERS)
        if response.status_code != 200:
            print(f"Error fetching page {page}: {response.status_code}")
            break
        data = response.json()
        if not data:
            break
        users.extend([user["login"] for user in data])
        page += 1
    return users

def unfollow_user(username):
    url = f"{BASE_URL}/user/following/{username}"
    response = requests.delete(url, headers=HEADERS)
    if response.status_code == 204:
        print(f"✅ Unfollowed: {username}")
    else:
        print(f"❌ Failed to unfollow {username}: {response.status_code}")

def main():
    print("🔁 Getting your following list...")
    following = get_paginated_users(f"{BASE_URL}/users/{USERNAME}/following")

    print("🔁 Getting your followers list...")
    followers = get_paginated_users(f"{BASE_URL}/users/{USERNAME}/followers")

    not_following_back = [user for user in following if user not in followers]

    print(f"\n📊 Total Following: {len(following)}")
    print(f"❌ Not Following Back: {len(not_following_back)}\n")

    for user in not_following_back:
        unfollow_user(user)
        time.sleep(1)  # ⏱️ 10-second delay added here to avoid shadowban

if __name__ == "__main__":
    main()
