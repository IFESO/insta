"""Print public reaction counts (followers, likes, comments) per post. Read only."""
import json
from post import call, first_line, IG
me = call(f"{IG}?fields=followers_count,media_count")
print("followers", me.get("followers_count"), "posts", me.get("media_count"))
for m in call(f"{IG}/media?fields=caption,like_count,comments_count,media_product_type,timestamp&limit=50").get("data", []):
    print(m.get("timestamp", "")[:16], m.get("media_product_type"), "like", m.get("like_count"), "comment", m.get("comments_count"), first_line(m.get("caption"))[:30])
