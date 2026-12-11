import re, pathlib
t = pathlib.Path("paper_front_matter.md").read_text(encoding="utf-8")
m = re.search(r"(?is)##\s*Abstract(.*?)(?=\n##\s)", t)
block = m.group(1)
segs = re.split(r"(?m)^###\s*(Background|Results|Conclusions)\s*$", block)
print("segments:", len(segs))
tot = 0
for i in range(1, len(segs), 2):
    label = segs[i]; body = segs[i+1]
    body = re.sub(r"<!--.*?-->", " ", body, flags=re.S)
    words = re.findall(r"[A-Za-z0-9][A-Za-z0-9'’./%\-–<>:=,+()]*", body)
    # count tokens more like a word processor: whitespace split excluding pure punctuation
    ws = [w for w in body.split() if re.search(r"[A-Za-z0-9]", w)]
    print(f"{label}: whitespace={len(ws)} regex={len(words)}")
    tot += len(ws)
print("TOTAL whitespace =", tot)
