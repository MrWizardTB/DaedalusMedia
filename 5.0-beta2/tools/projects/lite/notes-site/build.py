from pathlib import Path

posts = sorted(Path("posts").glob("*.md"))
for post in posts:
    title = post.read_text().splitlines()[0].lstrip("# ")
    print(title)
