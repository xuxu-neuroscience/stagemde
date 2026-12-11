import re, pathlib
def wc(s):
    return len([w for w in s.split() if re.search(r"[A-Za-z0-9]", w)])
for f in ["manuscript_genome_biology.md", "paper_front_matter.md"]:
    t = pathlib.Path(f).read_text(encoding="utf-8")
    a = t.split("## Abstract",1)[1].split("**Keywords:**",1)[0]
    print("="*20, f)
    print("raw abstract chars:", len(a))
    print("with headings:", wc(re.sub(r"###\s*\w+","",a)))
    segs = re.split(r"(?m)^###\s*(Background|Results|Conclusions)\s*$", a)
    print("n segs:", len(segs))
    tot=0
    for i in range(1,len(segs),2):
        n=wc(segs[i+1]); tot+=n
        print("  ", segs[i], n)
    print("  sum:", tot)
