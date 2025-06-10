
## 🔧 **Step 1: Python Install karo (Windows par)**

Agar aapke system me Python install nahi hai:

1. **Python download karo:**
   👉 [https://www.python.org/downloads/windows/](https://www.python.org/downloads/windows/)

2. Installer run karo:

   * **IMPORTANT:** "Add Python to PATH" ka checkbox tick karo.
   * Fir "Install Now" pe click karo.

3. Installation complete hone ke baad, Command Prompt (`cmd`) open karo aur check karo:

   ```bash
   python --version
   ```

   Agar version dikh raha hai (jaise `Python 3.13.4`), to installation successful hai ✅

---

## 📦 **Step 2: Required Python Library Install karo**

Command Prompt (`cmd`) me ye command run karo:

```bash
pip install requests
```

---

## 🔐 **Step 3: GitHub Personal Access Token banao**

1. GitHub par jao: [https://github.com/settings/tokens](https://github.com/settings/tokens)

2. **“Fine-grained token”** banao

3. Permissions me:

   * `read:user` ✅
   * `user:follow` ✅

4. Token copy karo aur safe jagah rakh lo (ye script me use hoga)

---

## 💻 **Step 4: Unfollowed My Following not follow back **

**Notepad** ya **VS Code** open karo, aur yeh code paste karo:
```
github_unfollow.py
```

```bash
import requests
import time

# ✅ Replace with your GitHub username and personal access token
USERNAME = "nikhilpatidar01" //Username Self Token Genrated
TOKEN = "ghp_your_actual_token_here"  // Add Githube Developer Genrate Token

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
    print("🔁 Fetching following list...")
    following = get_paginated_users(f"{BASE_URL}/users/{USERNAME}/following")

    print("🔁 Fetching followers list...")
    followers = get_paginated_users(f"{BASE_URL}/users/{USERNAME}/followers")

    not_following_back = [user for user in following if user not in followers]

    print(f"\n📊 Total Following: {len(following)}")
    print(f"❌ Not Following Back: {len(not_following_back)}\n")

    for user in not_following_back:
        unfollow_user(user)
        time.sleep(1)  # Wait 1 second between unfollows to avoid hitting rate limit

if __name__ == "__main__":
    main()

```

---
## 💾 Step 5: Script ko Save karo

* Save karo as: `github_unfollow.py`
* Location: Desktop ya kisi folder me

---

## ▶️ Step 6: Script run karo

Command Prompt open karo aur us folder me jao jahan script save ki:

```bash
cd Desktop
python github_unfollow.py
```

---
## 🔧 Gitube Follow user Particuler Githube User List
```
github_auto_follow.py
```
```bash
import requests
import time

# ✅ Replace with your GitHub username and personal access token
USERNAME = "nikhilpatidar01"
TOKEN = "ghp_your_actual_token_here"  # 🔒 Don't share it with anyone

BASE_URL = "https://api.github.com"
HEADERS = {
    "Accept": "application/vnd.github+json",
    "Authorization": f"token {TOKEN}"
}

# 🔁 Get all followers of the target user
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

# 🟢 Follow a user
def follow_user(username):
    url = f"{BASE_URL}/user/following/{username}"
    response = requests.put(url, headers=HEADERS)
    if response.status_code == 204:
        print(f"✅ Followed: {username}")
    else:
        print(f"❌ Failed to follow {username}: {response.status_code}")

# 🚀 Main function
def main():
    target_user = input("👉 Enter GitHub username whose followers you want to follow: ").strip()
    followers = get_followers(target_user)
    print(f"\n📊 Total followers found: {len(followers)}\n")

    for user in followers:
        follow_user(user)
        time.sleep(1)  # Respect GitHub API rate limits

if __name__ == "__main__":
    main()


```


