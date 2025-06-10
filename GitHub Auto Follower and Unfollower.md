
# 🚀 GitHub Auto Unfollow & Auto Follow Script Guide 

---

## 🔧 Step 1: Install Python (for Windows)

If Python is not already installed on your system:

1. Download Python from the official site:
   👉 [https://www.python.org/downloads/windows/](https://www.python.org/downloads/windows/)

2. Run the installer:

   * ✅ Make sure to **check** the option: “**Add Python to PATH**”
   * ✅ Then click on "**Install Now**"

3. After installation, open **Command Prompt** and verify:

```bash
python --version
```

If it shows something like `Python 3.13.4`, then installation was successful ✅

---

## 📦 Step 2: Install Required Python Library

Run this command in **Command Prompt** to install the `requests` library:

```bash
pip install requests
```

---

## 🔐 Step 3: Generate Your GitHub Personal Access Token

1. Go to GitHub token page:
   👉 [https://github.com/settings/tokens](https://github.com/settings/tokens)

2. Create a new **Fine-grained token**

3. During token creation, select these permissions:

   * ✅ `read:user`
   * ✅ `user:follow`

4. Copy the token and **keep it safe** — you will need it in the scripts.

---

## 💻 Step 4: Auto Unfollow Users Who Don’t Follow Back

Create a file named `github_unfollow.py` and paste the following code:

```python
import requests
import time

# ✅ Your GitHub username and token
USERNAME = "nikhilpatidar01"
TOKEN = "ghp_your_actual_token_here"  # Replace with your real token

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
        time.sleep(10)  # ⏱️ 10-second delay added here to avoid shadowban

if __name__ == "__main__":
    main()

```

---

## 💾 Step 5: Save the Script

* Save the file as `github_unfollow.py`
* Save it in a known location like `Desktop`

---

## ▶️ Step 6: Run the Script

Open **Command Prompt**, go to the script location and run:

```bash
cd Desktop
python github_unfollow.py
```

It will start unfollowing users who didn’t follow you back.

---

## 🤝 Step 7: Auto-Follow Someone's Followers

If you want to follow **another user’s followers**, create another script named `github_auto_follow.py` and paste this code:

```python
import requests
import time

# ✅ Your GitHub username and token
USERNAME = "nikhilpatidar01"
TOKEN = "ghp_your_actual_token_here"  # Replace with your real token

BASE_URL = "https://api.github.com"
HEADERS = {
    "Accept": "application/vnd.github+json",
    "Authorization": f"token {TOKEN}"
}

def get_followers(target_user):
    followers = []
    page = 1
    while True:
        url = f"{BASE_URL}/users/{target_user}/followers?per_page=100&page={page}"
        response = requests.get(url, headers=HEADERS)
        if response.status_code != 200:
            print(f"❌ Error fetching followers: {response.status_code}")
            break
        data = response.json()
        if not data:
            break
        followers.extend([user['login'] for user in data])
        page += 1
    return followers

def follow_user(username):
    url = f"{BASE_URL}/user/following/{username}"
    response = requests.put(url, headers=HEADERS)
    if response.status_code == 204:
        print(f"✅ Followed: {username}")
    else:
        print(f"❌ Failed to follow {username}: {response.status_code}")

def main():
    target_user = input("👉 Enter the GitHub username whose followers you want to follow: ").strip()
    followers = get_followers(target_user)
    print(f"\n📊 Total followers found: {len(followers)}\n")

    for user in followers:
        follow_user(user)
        time.sleep(10)  # ⏱️ 10-second delay added here to prevent shadowban/rate limit

if __name__ == "__main__":
    main()


```

---

### ✅ Result:

You now have **two working scripts**:

* `github_unfollow.py` → Unfollow users who don’t follow you back
* `github_auto_follow.py` → Auto-follow someone else's followers

---
