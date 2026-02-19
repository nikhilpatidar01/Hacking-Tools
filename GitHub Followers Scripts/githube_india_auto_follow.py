import requests
import time
import sys
import random
import math
from datetime import datetime, timedelta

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

def get_active_users():
    """Finds a list of random, active users from India."""
    print("🔎 Finding random active users from India...")
    try:
        # Search for users from India with a minimum number of repos and followers to ensure they are active.
        query = "location:india repos:>5 followers:>20"
        
        # First, find out how many total results there are to avoid requesting a page that doesn't exist.
        count_url = f"{BASE_URL}/search/users?q={query}&per_page=1"
        count_response = requests.get(count_url, headers=HEADERS)
        count_response.raise_for_status()
        total_count = count_response.json().get('total_count', 0)

        if total_count == 0:
            print("❌ Could not find any users from India with the current criteria.")
            return []

        # GitHub API returns max 1000 results for search. 100 per page = max 10 pages.
        # Calculate the actual last page available.
        last_page = min(math.ceil(total_count / 100), 10)
        if last_page == 0:
            last_page = 1
        random_page = random.randint(1, last_page)

        print(f"Found {total_count} users from India. Picking a random batch from page {random_page} of {last_page}...")

        # Now, get the users from the randomly selected page.
        url = f"{BASE_URL}/search/users?q={query}&per_page=100&page={random_page}"
        response = requests.get(url, headers=HEADERS)
        response.raise_for_status()
        data = response.json()
        
        users = data.get('items', [])
        if not users:
            # This is unlikely now but kept as a fallback.
            print("❌ Could not retrieve users from the selected page.")
            return []
            
        return [user['login'] for user in users]

    except requests.exceptions.HTTPError as e:
        print(f"❌ HTTP error while searching for users: {e.response.text}")
        return None
    except requests.exceptions.RequestException as e:
        print(f"❌ Network error while searching for users: {e}")
        return None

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

    # 2. Get random active users
    users_to_follow = get_active_users()

    if users_to_follow is None:
        # A more specific error message is now printed inside get_active_users()
        print("Aborting due to a previous error.", file=sys.stderr)
        sys.exit(1)
        
    total_found = len(users_to_follow)
    print(f"\n📊 Found {total_found} random active users to follow.\n")

    if total_found == 0:
        print("No users to follow this time. Try running the script again.")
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
    for user in users_to_follow:
        follow_user(user)
        time.sleep(0)  # ⏱️ User-requested delay

if __name__ == "__main__":
    main()
