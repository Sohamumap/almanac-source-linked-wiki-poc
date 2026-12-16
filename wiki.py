"""Build a personal wiki of people from WhatsApp, Gmail and Slack messages, where every
fact links back to the message it came from and conflicting facts are flagged, not merged."""
import re
from collections import defaultdict

PHONE = re.compile(r"\+?\d[\d \-]{7,}\d")


def norm_phone(p):
    d = re.sub(r"\D", "", p)
    return d[-10:]


def norm_name(n):
    return re.sub(r"[^a-z ]", "", n.lower()).strip()


class Resolver:
    """Union-find over identities: same email, same phone, or same Slack profile email."""

    def __init__(self):
        self.parent = {}

    def find(self, x):
        self.parent.setdefault(x, x)
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a, b):
        self.parent[self.find(a)] = self.find(b)


FACT_PATTERNS = {
    "works_at": re.compile(r"(?:I work at|I'm at|joined) ([A-Z][\w&]+)"),
    "lives_in": re.compile(r"(?:I live in|moved to) ([A-Z][a-z]+)"),
    "birthday": re.compile(r"my birthday is (\w+ \d{1,2})", re.I),
}


def build(messages, contacts):
    r = Resolver()
    names = {}
    for c in contacts:  # contact cards link identifiers
        ids = [f"email:{e.lower()}" for e in c.get("emails", [])] + [f"phone:{norm_phone(p)}" for p in c.get("phones", [])] + \
              [f"slack:{s}" for s in c.get("slack", [])]
        for i in ids[1:]:
            r.union(ids[0], i)
        names[ids[0]] = c["name"]
    facts = defaultdict(lambda: defaultdict(list))
    for m in messages:
        pid = r.find(m["from"])
        for fact, pat in FACT_PATTERNS.items():
            for val in pat.findall(m["text"]):
                facts[pid][fact].append({"value": val, "source": m["id"], "date": m["date"]})
    wiki = {}
    for pid, fs in facts.items():
        name = next((names[k] for k in names if r.find(k) == pid), pid)
        page = {}
        for fact, obs in fs.items():
            vals = sorted({o["value"] for o in obs})
            latest = max(obs, key=lambda o: o["date"])
            page[fact] = {"value": latest["value"], "sources": [o["source"] for o in obs],
                          "conflict": len(vals) > 1, "all_values": vals}
        wiki[name] = page
    return wiki


def render(wiki):
    lines = []
    for name, page in sorted(wiki.items()):
        lines.append(f"## {name}")
        for fact, f in sorted(page.items()):
            flag = f"  (CONFLICT: {', '.join(f['all_values'])}, showing newest)" if f["conflict"] else ""
            lines.append(f"- {fact.replace('_', ' ')}: {f['value']} [{', '.join(f['sources'])}]{flag}")
    return "\n".join(lines)
