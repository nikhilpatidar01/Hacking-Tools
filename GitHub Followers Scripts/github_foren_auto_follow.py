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
    """Finds active users by getting contributors from a recently updated, popular repository."""
    print("🔎 Finding a popular, recently updated repository...")
    try:
        # 1. Find popular repositories updated recently.
        one_month_ago = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        query = f"stars:>1000 pushed:>{one_month_ago}"
        # Sort by most recently updated to get fresh projects
        url = f"{BASE_URL}/search/repositories?q={query}&sort=updated&order=desc&per_page=50"
        
        repo_response = requests.get(url, headers=HEADERS)
        repo_response.raise_for_status()
        repos = repo_response.json().get('items', [])

        if not repos:
            print("❌ Could not find any popular repositories updated recently. The criteria might be too narrow.")
            return []

        # 2. Pick a random repository from the list.
        random_repo = random.choice(repos)
        repo_full_name = random_repo['full_name']
        print(f"✅ Found repository '{repo_full_name}'. Finding its contributors...")

        # 3. Get contributors for that repository.
        contrib_url = f"{BASE_URL}/repos/{repo_full_name}/contributors?per_page=100"
        contrib_response = requests.get(contrib_url, headers=HEADERS)
        
        # A 204 No Content response is valid if a repo has no listed contributors, handle it gracefully
        if contrib_response.status_code == 204:
            print(f"ℹ️ Repository '{repo_full_name}' has no contributors listed via the API.")
            return []

        contrib_response.raise_for_status()
        contributors = contrib_response.json()

        if not contributors:
            print(f"❌ Repository '{repo_full_name}' has no contributors listed via the API.")
            return []

        # Filter out bots (users with type 'Bot')
        user_logins = [user['login'] for user in contributors if user.get('type') == 'User']
        return user_logins

    except requests.exceptions.HTTPError as e:
        # Check for 422 Unprocessable Entity, which can happen with complex searches
        if e.response and e.response.status_code == 422:
             print(f"❌ API validation failed. The search query might be malformed. Details: {e.response.text}")
        else:
             print(f"❌ HTTP error while searching: {e}")
        return None
    except requests.exceptions.RequestException as e:
        print(f"❌ Network error while searching: {e}")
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
