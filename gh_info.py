"""List pull requests by state."""

import argparse
import csv
import json
import os
from datetime import datetime
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


def list_pull_requests(repository="deccico/test123", state="open"):
    query = urlencode({"state": state})
    url = f"https://api.github.com/repos/{repository}/pulls?{query}"
    return get_json(url)


def get_json(url):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "python-urllib-github-client",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    request = Request(url, headers=headers)
    token = os.getenv("GITHUB_TOKEN")
    if token:
        request.add_unredirected_header("Authorization", f"Bearer {token}")

    try:
        with urlopen(request, timeout=10) as response:
            return json.load(response)
    except HTTPError as error:
        raise SystemExit(f"HTTP {error.code}: {error.reason}") from error
    except (URLError, TimeoutError, json.JSONDecodeError) as error:
        raise SystemExit(f"Could not fetch pull request data: {error}") from error


def create_csv_info(pr_data):
    """
    Create a csv file with pull request information.

    CSV Output Requirements:
    Author information (GitHub user details)
    Merger information (same as author for this exercise)
    Pull request details:
    Number of additions
    Number of deletions
    PR creation timestamp
    PR merge timestamp
    Time difference between creation and merge
    """

    time_format = "%Y-%m-%dT%H:%M:%S%z"
    with open("pull_requests.csv", "w", newline="") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["author", "merger", "additions", "deletions", "created_at", "merged_at", "time_to_merge"])
        for pr in pr_data:
            merged_at = pr.get("merged_at")
            if not merged_at:
                continue

            # GitHub's list response omits change counts and merged_by.
            if "additions" not in pr or "deletions" not in pr:
                pr = get_json(pr["url"])
            author = (pr.get("user") or {}).get("login", "unknown")
            merger = (pr.get("merged_by") or {}).get("login", author)
            created_at = pr["created_at"]
            time_to_merge = datetime.strptime(merged_at, time_format) - datetime.strptime(created_at, time_format)
            writer.writerow([author, merger, pr["additions"], pr["deletions"], created_at, merged_at, time_to_merge])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repository", nargs="?", default="deccico/test123", help="OWNER/REPO")
    parser.add_argument("--state", choices=["open", "closed", "all"], default="all")
    args = parser.parse_args()

    create_csv_info(list_pull_requests(args.repository, args.state))


    #for pr in list_pull_requests(args.repository, args.state):
        #author = (pr.get("user") or {}).get("login", "unknown")
        #print(f"#{pr['number']} {pr['title']} (by {author})")

