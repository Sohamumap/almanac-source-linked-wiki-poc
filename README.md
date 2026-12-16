# Source-linked people wiki from your messages

**An independent proof of concept for Almanac, built by Soham Umap ([Narrator Systems](https://narrator.systems)).**

> I am not affiliated with Almanac. I read your public site and launch post, worked out a problem I think you are likely to face as you grow, and built a small working answer to it. Everything here runs on made-up sample data. Nothing comes from your systems.

## What I understand you do

Almanac builds a personal knowledge base from your conversations across apps such as WhatsApp, Gmail and Slack, so you can recall what people told you and where.

## The problem I think you face

The same person shows up as a phone number in WhatsApp, an email address in Gmail and a user id in Slack. Merge them wrongly and two people's lives get mixed; fail to merge and the wiki is fragmented. People also change jobs and cities, so an assistant that states an old fact with confidence, without showing where it came from, quickly loses the user's trust.

## What this proof of concept does

- Resolves identities across apps with union-find over contact cards (emails, normalised phone numbers, Slack ids).
- Extracts simple facts (where someone works, lives, their birthday) and keeps every source message id beside each fact.
- When two sources disagree, flags the conflict, keeps all values and shows the newest, instead of silently overwriting.
- Renders a readable wiki page per person with source links on every line.

## How it works

```mermaid
flowchart TD
    A[Contacts: emails, phones, Slack ids] --> B[Normalise phones and emails]
    B --> C[Union-find: one identity per person]
    D[Messages from WhatsApp, Gmail, Slack] --> E[Map sender to identity]
    C --> E
    E --> F[Extract facts: works at, lives in, birthday]
    F --> G[Attach source message id and date]
    G --> H{Sources disagree?}
    H -->|yes| I[Flag conflict, keep all values, show newest]
    H -->|no| J[Single value]
    I & J --> K[Wiki page with source links per line]
```

## Architecture

```mermaid
flowchart LR
    WA[WhatsApp export] --> ING[Ingest]
    GM[Gmail] --> ING
    SL[Slack] --> ING
    ING --> RES[wiki.Resolver]
    ING --> FX[Fact extraction]
    RES --> BLD[wiki.build]
    FX --> BLD
    BLD --> RND[wiki.render]
    RND --> UI[Almanac app]
```

## Run it

Needs Python 3.10 or newer. No other packages are needed except `pytest` for the tests.

```bash
python3 demo.py          # runs the end-to-end demo on the sample data
python3 -m pytest -q     # runs the tests (4 passed)
```

## Demo output

```text
## Dev Kapoor
- birthday: July 14 [gmail:9c3e]
- works at: Contoso [wa:2210]
## Priya Raman
- lives in: Denver [wa:1042, slack:C1/88]  (CONFLICT: Austin, Denver, showing newest)
- works at: Northwind [gmail:7a1f]
```

## What's in the repo

| File | What it does |
|---|---|
| `wiki.py` | Identity resolution, fact extraction with sources, conflict handling and rendering |
| `data/inbox.json` | Made-up contacts and messages across three apps |
| `demo.py` | Builds and prints the wiki |
| `tests/` | Tests for phone normalisation, merging, sources and conflicts |

## What I inferred, and the limits

I inferred this from Almanac's description of a knowledge base built from your conversations. I don't know your extraction approach; the regex patterns stand in for an LLM extractor, and the point is the provenance and conflict handling around it. Everything runs locally on made-up data.

This is a starting point, sized to show the approach in an afternoon's read, not a finished product. In a real engagement I would build it against your actual stack, data and edge cases.

## Work with me

I'm Soham Umap, founder of [Narrator Systems](https://narrator.systems). I build practical AI agents and automation, and I'd be glad to take this further with your team, whether that means hardening this idea, building something adjacent, or a written review of where your product could improve.

- Website: [narrator.systems](https://narrator.systems)
- GitHub: [@Sohamumap](https://github.com/Sohamumap)
