from wiki import build, norm_phone, Resolver

def test_phone_normalisation():
    assert norm_phone("+1 (415) 555-0101") == norm_phone("415.555.0101") == "4155550101"

def test_resolver_links_identities():
    r = Resolver(); r.union("a", "b"); r.union("b", "c")
    assert r.find("a") == r.find("c")

def test_merges_across_apps_with_sources():
    c = [{"name": "P", "emails": ["p@x"], "phones": ["4155550101"]}]
    m = [{"id": "wa:1", "from": "phone:4155550101", "date": "2026-01-01", "text": "I live in Austin"},
         {"id": "g:1", "from": "email:p@x", "date": "2026-02-01", "text": "I joined Acme"}]
    w = build(m, c)["P"]
    assert w["lives_in"]["sources"] == ["wa:1"] and w["works_at"]["value"] == "Acme"

def test_conflict_flagged_newest_shown():
    c = [{"name": "P", "emails": ["p@x"]}]
    m = [{"id": "1", "from": "email:p@x", "date": "2026-01-01", "text": "I live in Austin"},
         {"id": "2", "from": "email:p@x", "date": "2026-05-01", "text": "I moved to Denver"}]
    f = build(m, c)["P"]["lives_in"]
    assert f["conflict"] and f["value"] == "Denver" and f["sources"] == ["1", "2"]
