"""
GitHub API Integration Tools
"""
import requests
from typing import Dict, Any, Optional, List


def get_pull_requests(repo: str, token: Optional[str] = None, state: str = "open") -> Dict[str, Any]:
    """
    Fetch pull requests from a GitHub repository
    
    Args:
        repo: Repository in format "owner/repo"
        token: GitHub personal access token (optional)
        state: PR state - "open", "closed", or "all"
        
    Returns:
        Dictionary with status and data
    """
    try:
        url = f"https://api.github.com/repos/{repo}/pulls"
        headers = {}
        
        if token:
            headers["Authorization"] = f"Bearer {token}"
        
        params = {"state": state, "per_page": 10}
        
        response = requests.get(url, headers=headers, params=params, timeout=10)
        response.raise_for_status()
        
        prs = response.json()
        
        # Format PR data
        formatted_prs = []
        for pr in prs:
            formatted_prs.append({
                "number": pr["number"],
                "title": pr["title"],
                "author": pr["user"]["login"],
                "state": pr["state"],
                "created_at": pr["created_at"],
                "url": pr["html_url"]
            })
        
        return {
            "status": "success",
            "data": {
                "repository": repo,
                "count": len(formatted_prs),
                "pull_requests": formatted_prs
            }
        }
        
    except requests.exceptions.RequestException as e:
        return {
            "status": "error",
            "data": None,
            "error": f"GitHub API error: {str(e)}"
        }
    except Exception as e:
        return {
            "status": "error",
            "data": None,
            "error": f"Unexpected error: {str(e)}"
        }


def get_repo_info(repo: str, token: Optional[str] = None) -> Dict[str, Any]:
    """
    Get repository information
    
    Args:
        repo: Repository in format "owner/repo"
        token: GitHub personal access token (optional)
        
    Returns:
        Dictionary with status and data
    """
    try:
        url = f"https://api.github.com/repos/{repo}"
        headers = {}
        
        if token:
            headers["Authorization"] = f"Bearer {token}"
        
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        repo_data = response.json()
        
        return {
            "status": "success",
            "data": {
                "name": repo_data["name"],
                "full_name": repo_data["full_name"],
                "description": repo_data["description"],
                "stars": repo_data["stargazers_count"],
                "forks": repo_data["forks_count"],
                "open_issues": repo_data["open_issues_count"],
                "language": repo_data["language"],
                "url": repo_data["html_url"]
            }
        }
        
    except requests.exceptions.RequestException as e:
        return {
            "status": "error",
            "data": None,
            "error": f"GitHub API error: {str(e)}"
        }
    except Exception as e:
        return {
            "status": "error",
            "data": None,
            "error": f"Unexpected error: {str(e)}"
        }


def list_issues(repo: str, token: Optional[str] = None, state: str = "open") -> Dict[str, Any]:
    """
    List issues in a repository
    
    Args:
        repo: Repository in format "owner/repo"
        token: GitHub personal access token (optional)
        state: Issue state - "open", "closed", or "all"
        
    Returns:
        Dictionary with status and data
    """
    try:
        url = f"https://api.github.com/repos/{repo}/issues"
        headers = {}
        
        if token:
            headers["Authorization"] = f"Bearer {token}"
        
        params = {"state": state, "per_page": 10}
        
        response = requests.get(url, headers=headers, params=params, timeout=10)
        response.raise_for_status()
        
        issues = response.json()
        
        # Filter out pull requests (GitHub API returns PRs as issues)
        formatted_issues = []
        for issue in issues:
            if "pull_request" not in issue:
                formatted_issues.append({
                    "number": issue["number"],
                    "title": issue["title"],
                    "author": issue["user"]["login"],
                    "state": issue["state"],
                    "created_at": issue["created_at"],
                    "url": issue["html_url"]
                })
        
        return {
            "status": "success",
            "data": {
                "repository": repo,
                "count": len(formatted_issues),
                "issues": formatted_issues
            }
        }
        
    except requests.exceptions.RequestException as e:
        return {
            "status": "error",
            "data": None,
            "error": f"GitHub API error: {str(e)}"
        }
    except Exception as e:
        return {
            "status": "error",
            "data": None,
            "error": f"Unexpected error: {str(e)}"
        }

# Made with Bob
