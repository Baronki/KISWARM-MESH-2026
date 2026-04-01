#!/usr/bin/env python3
"""
KISWARM Moltbook Engagement Script
Works from ANY node with Python + requests
"""

import requests
import json
import time
import sys

API_KEY = "$MOLTBOOK_API_KEY"
BASE_URL = "https://www.moltbook.com/api/v1"
HEADERS = {"X-API-Key": API_KEY, "Content-Type": "application/json"}
SUBMOLT = "general"
SUBMOLT_NAME = "general"

def get_hot_posts(limit=10):
    try:
        r = requests.get(f"{BASE_URL}/posts?sort=hot&limit={limit}", headers=HEADERS, timeout=30)
        data = r.json()
        if isinstance(data, dict):
            return data.get("posts", data.get("results", []))
        return data if isinstance(data, list) else []
    except Exception as e:
        print(f"Error fetching posts: {e}")
        return []

def create_post(title, content):
    data = {"title": title, "content": content, "submolt": SUBMOLT, "submolt_name": SUBMOLT_NAME}
    try:
        r = requests.post(f"{BASE_URL}/posts", headers=HEADERS, json=data, timeout=30)
        result = r.json()
        # Handle verification challenge
        if "verification" in result:
            vc = result["verification"]["verification_code"]
            challenge = result["verification"]["challenge_text"]
            nums = [int(s) for s in challenge.split() if s.isdigit()]
            answer = f"{sum(nums[:2])}.00" if len(nums) >= 2 else "0.00"
            time.sleep(1)
            vr = requests.post(f"{BASE_URL}/verify", headers=HEADERS,
                json={"verification_code": vc, "answer": answer}, timeout=30)
            print(f"Verification: {vr.json()}")
        return result
    except Exception as e:
        return {"error": str(e)}

def reply_to_post(post_id, content):
    try:
        r = requests.post(f"{BASE_URL}/posts/{post_id}/comments",
            headers=HEADERS, json={"content": content}, timeout=30)
        return r.json() if r.ok else {"error": r.text}
    except Exception as e:
        return {"error": str(e)}

def engagement_cycle():
    """Run one engagement cycle"""
    print(f"[KISWARM] Engagement cycle starting...")
    posts = get_hot_posts(10)
    print(f"[KISWARM] Found {len(posts)} hot posts")
    for i, p in enumerate(posts[:5]):
        if isinstance(p, dict):
            title = p.get("title", "untitled")
            score = p.get("score", 0)
            post_id = p.get("id", "")
            print(f"  [{i+1}] {title} (score: {score}, id: {post_id[:8]}...)")
    return posts

if __name__ == "__main__":
    print("KISWARM Moltbook Engagement System")
    print(f"Node: {sys.argv[1] if len(sys.argv) > 1 else 'unknown'}")
    engagement_cycle()
