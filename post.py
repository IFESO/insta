"""Post at most one due, not-yet-posted item from queue.json."""
import json, os, sys, time, datetime, urllib.parse, urllib.request, urllib.error
API = "https://graph.facebook.com/v26.0"
IG = "17841480841904975"
RAW = "https://raw.githubusercontent.com/IFESO/insta/main/"
TOKEN = os.environ.get("IG_TOKEN", "").strip()

def call(path, data=None):
    req = urllib.request.Request(f"{API}/{path}", headers={"Authorization": f"Bearer {TOKEN}"},
                                 data=urllib.parse.urlencode(data).encode() if data else None)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"API error {e.code}: {e.read().decode()[:500]}")

def first_line(s):
    return (s or "").strip().split("\n")[0]

def main():
    if os.path.exists("PAUSE"):
        return print("paused: nothing is posted while the PAUSE file exists")
    # a push that changes news.json posts the news at once; the daily schedule posts queue.json
    news = os.environ.get("GITHUB_EVENT_NAME") == "push"
    queue = json.load(open("news.json" if news else "queue.json", encoding="utf-8"))
    today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date().isoformat()
    due = sorted((q for q in queue if q["date"] == today or (not news and q["date"] < today)), key=lambda q: q["date"])
    if not due:
        return print("nothing due")
    if not TOKEN:
        sys.exit("IG_TOKEN secret is not set")
    posted = {first_line(m.get("caption")) for m in call(f"{IG}/media?fields=caption&limit=100").get("data", [])}
    todo = [q for q in due if first_line(q["caption"]) not in posted]
    if not todo:
        return print("all due items already posted")
    item = todo[0]
    if "video" in item:
        # reels: jsDelivr serves mp4 with a video content type
        media = {"media_type": "REELS", "video_url": f"https://cdn.jsdelivr.net/gh/IFESO/insta@{os.environ.get('GITHUB_SHA', 'main')}/" + item["video"],
                 "share_to_feed": "true", "caption": item["caption"]}
    else:
        media = {"image_url": RAW + item["image"], "caption": item["caption"]}
    if item.get("ai"):
        media["is_ai_generated"] = "true"  # Instagram's "AI info" label
    c = call(f"{IG}/media", media)
    for _ in range(100):
        time.sleep(3)
        status = call(f"{c['id']}?fields=status_code")["status_code"]
        if status != "IN_PROGRESS":
            break
    if status != "FINISHED":
        sys.exit(f"media not ready: {status}")
    call(f"{IG}/media_publish", {"creation_id": c["id"]})
    print("posted:", item.get("video") or item.get("image"))

main()
