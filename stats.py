"""Print public reaction counts (followers, likes, comments) per post. Read only."""
import json, os, urllib.request
API = "https://graph.facebook.com/v26.0"
IG = "17841480841904975"

def call(path):
    req = urllib.request.Request(f"{API}/{path}", headers={"Authorization": f"Bearer {os.environ['IG_TOKEN'].strip()}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)

def first_line(s):
    return (s or "").strip().split("\n")[0]

me = call(f"{IG}?fields=followers_count,media_count")
print("followers", me.get("followers_count"), "posts", me.get("media_count"))
for m in call(f"{IG}/media?fields=caption,like_count,comments_count,media_product_type,timestamp&limit=50").get("data", []):
    print(m.get("timestamp", "")[:16], m.get("media_product_type"), "like", m.get("like_count"), "comment", m.get("comments_count"), first_line(m.get("caption"))[:30])
# checked 2026-12-28T00:05:13Z
# checked 2027-01-01T10:10:27Z
# checked 2027-01-01T10:15:33Z
# checked 2027-01-01T10:34:17Z
