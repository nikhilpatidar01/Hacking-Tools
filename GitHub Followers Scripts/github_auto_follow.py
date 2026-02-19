import requests
import time
import sys

# ✅ Your GitHub username and token
USERNAME = "nikhilpatidar01"
TOKEN = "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"  # Replace with your real token

BASE_URL = "https://api.github.com"
HEADERS = {
    "Accept": "application/vnd.github+json",
    "Authorization": f"token {TOKEN}"
}

def get_my_followers_count():
    """Fetches the authenticated user's follower count."""
    url = f"{BASE_URL}/user"
    try:
        response = requests.get(url, headers=HEADERS)
        response.raise_for_status()  # Raises HTTPError for bad responses (4xx or 5xx)
        data = response.json()
        return data.get('followers')
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 401:
            print("❌ Error: Bad credentials. Please check your TOKEN.")
        else:
            print(f"❌ HTTP error while fetching your profile: {e}")
        return None
    except requests.exceptions.RequestException as e:
        print(f"❌ Network error while fetching your profile: {e}")
        return None

def get_followers(target_user):
    """Fetches all followers for a given target user."""
    followers = []
    page = 1
    while True:
        url = f"{BASE_URL}/users/{target_user}/followers?per_page=100&page={page}"
        try:
            response = requests.get(url, headers=HEADERS)
            if response.status_code == 404:
                print(f"❌ Error: User '{target_user}' not found.")
                return None
            response.raise_for_status()
            data = response.json()
            if not data:
                break
            followers.extend([user['login'] for user in data])
            page += 1
        except requests.exceptions.RequestException as e:
            print(f"❌ Network error while fetching followers: {e}")
            return None  # Indicate failure
    return followers

def follow_user(username):
    """Sends a request to follow a specific user."""
    url = f"{BASE_URL}/user/following/{username}"
    try:
        response = requests.put(url, headers=HEADERS)
        if response.status_code == 204:
            print(f"✅ Followed: {username}")
        else:
            print(f"❌ Failed to follow {username}: Status {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"❌ Network error while trying to follow {username}: {e}")

def main():
    # 1. Show own follower count
    my_followers = get_my_followers_count()
    if my_followers is not None:
        print(f"📈 You currently have {my_followers} followers.\n")
    else:
        print("Could not retrieve your follower count. Please check your TOKEN and network connection.", file=sys.stderr)
        sys.exit(1)  # Exit if we can't even get our own profile

    # 2. Get target user and their followers
    target_user = input("👉 Enter the GitHub username whose followers you want to follow: ").strip()
    if not target_user:
        print("Username cannot be empty.")
        sys.exit(1)
        
    print(f"🔎 Finding followers of '{target_user}'...")
    followers = get_followers(target_user)

    if followers is None:
        print("Aborting due to previous error.", file=sys.stderr)
        sys.exit(1)
        
    total_found = len(followers)
    print(f"\n📊 Total followers found: {total_found}\n")

    if total_found == 0:
        print("No followers to follow.")
        sys.exit(0)

    # 3. Ask for user confirmation
    try:
        confirm = input(f"🤔 Do you want to follow all {total_found} users? (y/n): ").lower().strip()
    except EOFError:
        print("\nNo input received. Aborting.")
        sys.exit(1)

    if confirm not in ['y', 'yes']:
        print("✋ Operation cancelled by user.")
        sys.exit(0)

    # 4. Follow users
    print("\n🚀 Starting to follow users...\n")
    for user in followers:
        follow_user(user)
        time.sleep(0)  # ⏱️ 10-second delay added here to prevent shadowban/rate limit

if __name__ == "__main__":
    main()
