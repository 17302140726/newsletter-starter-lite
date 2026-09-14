#!/usr/bin/env python3
"""
Newsletter Starter Lite — turn a markdown file into a ready-to-send HTML
newsletter and manage your subscriber list in a plain CSV. Zero dependencies.

Exit codes: 0 = ok, 1 = runtime error, 2 = usage error.

Quick start:
  python3 newsletter_starter_lite.py --build issue.md -o newsletter.html
  python3 newsletter_starter_lite.py --add reader@example.com
  python3 newsletter_starter_lite.py --list
  python3 newsletter_starter_lite.py --self-test
"""
import argparse
import csv
import os
import re
import sys
import html

SUBS_FILE = "subscribers.csv"
FIELDS = ["email", "added", "source"]


# ---------------- markdown -> HTML (minimal, email-safe) ----------------

def _inline(s: str) -> str:
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<!\*)\*([^*]+?)\*(?!\*)", r"<em>\1</em>", s)
    s = re.sub(r"`([^`]+?)`", r"<code>\1</code>", s)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)",
               r'<a href="\2">\1</a>', s)
    return s


def md_to_html(md: str, title: str = "") -> str:
    lines = md.replace("\r\n", "\n").split("\n")
    out, i, in_ul, in_ol, in_code = [], 0, False, False, False
    code_buf = []

    def close_lists():
        nonlocal in_ul, in_ol
        if in_ul:
            out.append("</ul>")
            in_ul = False
        if in_ol:
            out.append("</ol>")
            in_ol = False

    while i < len(lines):
        ln = lines[i]
        if ln.strip().startswith("```"):
            close_lists()
            if in_code:
                out.append("<pre><code>" + html.escape("\n".join(code_buf)) +
                           "</code></pre>")
                code_buf = []
                in_code = False
            else:
                in_code = True
            i += 1
            continue
        if in_code:
            code_buf.append(ln)
            i += 1
            continue
        if not ln.strip():
            close_lists()
            i += 1
            continue
        m = re.match(r"^(#{1,4})\s+(.*)$", ln)
        if m:
            close_lists()
            lvl = len(m.group(1))
            out.append(f"<h{lvl}>{_inline(m.group(2))}</h{lvl}>")
            i += 1
            continue
        if re.match(r"^[-*]\s+", ln.strip()):
            if not in_ul:
                close_lists()
                out.append("<ul>")
                in_ul = True
            item = re.sub(r"^[-*]\s+", "", ln.strip())
            out.append(f"<li>{_inline(item)}</li>")
            i += 1
            continue
        m = re.match(r"^\d+\.\s+", ln.strip())
        if m:
            if not in_ol:
                close_lists()
                out.append("<ol>")
                in_ol = True
            item = re.sub(r"^\d+\.\s+", "", ln.strip())
            out.append(f"<li>{_inline(item)}</li>")
            i += 1
            continue
        close_lists()
        out.append(f"<p>{_inline(ln.strip())}</p>")
        i += 1
    close_lists()
    if in_code:
        out.append("<pre><code>" + html.escape("\n".join(code_buf)) +
                   "</code></pre>")
    body = "\n".join(out)
    t = html.escape(title or "Newsletter")
    unsub = ("You receive this because you subscribed. "
             "Reply with STOP to unsubscribe.")
    return f"""<!DOCTYPE html>
<html><body style="margin:0;padding:0;background:#f4f4f7;">
<div style="max-width:600px;margin:0 auto;padding:24px;font-family:Arial,Helvetica,sans-serif;color:#222;background:#ffffff;">
<div style="border-bottom:3px solid #3D7BFF;padding-bottom:8px;margin-bottom:16px;">
<span style="font-size:20px;font-weight:bold;color:#3D7BFF;">{t}</span></div>
{body}
<div style="margin-top:32px;padding-top:12px;border-top:1px solid #ddd;font-size:12px;color:#888;">
{unsub}</div>
</div></body></html>"""


# ---------------- subscriber CSV ----------------

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def load_subs(path=SUBS_FILE):
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return [r for r in csv.DictReader(f) if r.get("email")]


def save_subs(rows, path=SUBS_FILE):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)


def add_sub(email, source="manual", path=SUBS_FILE):
    email = email.strip().lower()
    if not EMAIL_RE.match(email):
        print(f"INVALID_EMAIL: {email}")
        return 1
    rows = load_subs(path)
    if any(r["email"] == email for r in rows):
        print(f"DUPLICATE: {email}")
        return 0
    import datetime
    rows.append({"email": email,
                 "added": datetime.date.today().isoformat(),
                 "source": source})
    save_subs(rows, path)
    print(f"ADDED: {email} (total {len(rows)})")
    return 0


def remove_sub(email, path=SUBS_FILE):
    email = email.strip().lower()
    rows = load_subs(path)
    kept = [r for r in rows if r["email"] != email]
    if len(kept) == len(rows):
        print(f"NOT_FOUND: {email}")
        return 1
    save_subs(kept, path)
    print(f"REMOVED: {email} (total {len(kept)})")
    return 0


def list_subs(path=SUBS_FILE):
    rows = load_subs(path)
    for r in rows:
        print(f"{r['email']}\t{r.get('added','')}\t{r.get('source','')}")
    print(f"TOTAL: {len(rows)}")
    return 0


# ---------------- self test ----------------

def self_test():
    ok = True

    def check(name, cond):
        nonlocal ok
        print(("PASS " if cond else "FAIL ") + name)
        ok = ok and cond

    h = md_to_html("# Hi\n\nHello **world** and `code`.\n\n- a\n- b\n\n"
                   "1. one\n2. two\n\n[link](https://example.com)")
    check("h1 rendered", "<h1>Hi</h1>" in h)
    check("bold rendered", "<strong>world</strong>" in h)
    check("code rendered", "<code>code</code>" in h)
    check("ul rendered", "<li>a</li>" in h and "<ul>" in h)
    check("ol rendered", "<li>one</li>" in h and "<ol>" in h)
    check("link rendered", 'href="https://example.com"' in h)
    check("xss escaped", md_to_html("<script>x</script>").count("<script>") == 0)

    import tempfile
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "subs.csv")
        rc1 = add_sub("A@Example.com ", path=p)
        rc2 = add_sub("a@example.com", path=p)
        rc3 = add_sub("bad-email", path=p)
        rows = load_subs(p)
        check("add ok", rc1 == 0 and len(rows) == 1)
        check("dedupe", rc2 == 0 and len(rows) == 1)
        check("bad email rc=1", rc3 == 1)
        check("remove ok", remove_sub("a@example.com", path=p) == 0
              and len(load_subs(p)) == 0)
        check("remove missing rc=1",
              remove_sub("ghost@example.com", path=p) == 1)
    print("SELF-TEST:", "ALL PASS" if ok else "FAILURES")
    return 0 if ok else 1


# ---------------- main ----------------

def main():
    ap = argparse.ArgumentParser(description="Newsletter Starter Lite")
    ap.add_argument("--build", metavar="ISSUE.md", help="markdown issue -> HTML")
    ap.add_argument("-o", "--out", default="newsletter.html")
    ap.add_argument("--title", default="", help="newsletter brand title")
    ap.add_argument("--add", metavar="EMAIL")
    ap.add_argument("--remove", metavar="EMAIL")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--subs", default=SUBS_FILE)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        return self_test()
    if args.add:
        return add_sub(args.add, path=args.subs)
    if args.remove:
        return remove_sub(args.remove, path=args.subs)
    if args.list:
        return list_subs(path=args.subs)
    if args.build:
        try:
            with open(args.build, encoding="utf-8") as f:
                md = f.read()
        except OSError as e:
            print(f"READ_ERROR: {e}")
            return 1
        title = args.title
        if not title:
            first = md.lstrip().split("\n", 1)[0]
            m = re.match(r"^#\s+(.+?)\s*$", first)
            title = m.group(1) if m else "Newsletter"
        out = md_to_html(md, title)
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(out)
        print(f"WROTE: {args.out} ({len(out)} bytes, title={title!r})")
        return 0
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
