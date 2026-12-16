import json
from wiki import build, render
d = json.load(open("data/inbox.json"))
print(render(build(d["messages"], d["contacts"])))
