# newsletter-starter-lite

Free, zero-dependency newsletter starter: turn a markdown file into a
ready-to-send HTML email and manage your subscriber list in a plain CSV.
No SaaS bill, no database, no npm install.

## Why

Newsletters are still the highest-ROI channel for small businesses — but
every tool wants $15–$99/month before you have 100 subscribers. This lite
edition covers the two things you actually need on day one:

1. **Write in markdown, send HTML.** `--build issue.md` renders headings,
   bold/italic, links, lists, code blocks and paragraphs into a clean,
   email-safe HTML template with your brand title and an unsubscribe footer.
2. **Own your subscriber list.** A plain `subscribers.csv` you can open in
   Excel: validated, deduplicated, exportable forever. No lock-in.

## Install

None. Single file, Python 3.8+ standard library only.

```bash
python3 newsletter_starter_lite.py --self-test   # verify on your machine
```

## Usage

```bash
# Build a ready-to-send HTML email from markdown
python3 newsletter_starter_lite.py --build issue.md -o newsletter.html
python3 newsletter_starter_lite.py --build issue.md --title "My Brand"

# Manage subscribers (validated + deduplicated)
python3 newsletter_starter_lite.py --add reader@example.com
python3 newsletter_starter_lite.py --remove reader@example.com
python3 newsletter_starter_lite.py --list
```

Exit codes follow the cron contract: `0` ok, `1` runtime error, `2` usage
error — so you can chain it in scripts and alert on failure.

## What the Pro edition adds

The [Pro edition](https://qiliang.gumroad.com/l/gymkud) extends this into a
full newsletter operations kit: campaign scheduling helpers, open/click
tracking hooks, bounce handling, template themes, and a runbook for your
first 100 subscribers.

→ **[Newsletter Starter Pro — $19 on Gumroad](https://qiliang.gumroad.com/l/gymkud)**

## License

MIT — use it commercially, no attribution required.
