"""Parse the DiscordChatExporter JSON export in eyes/ into a lean, greppable corpus.

Input : eyes/*.json  (DiscordChatExporter "JSON" format, one file per channel/thread)
Output: corpus/threads/<slug>.md   one readable file per thread (chronological)
        corpus/manifest.json        index of every thread (id, name, category, counts, dates, authors)
        corpus/manifest.md          same index, human-readable, sorted by category then activity
        corpus/attachments.tsv      every attachment (thread, msg id, ts, author, filename, bytes, url)

Why: the raw export is 139 MB of nested JSON (60k messages). This flattens it to
plain text you can grep/read cheaply. Run once; re-run if the export is refreshed.

Notes on the export (verified 2026-07-11):
  - This export config has NO reply/reference field, so there is no reply graph.
  - Attachments are URL-only (not downloaded); the CDN urls are signed and expire,
    so attachment BODIES (incl. the message.txt ciphertext files) are not recoverable
    from this export. attachments.tsv catalogs what existed for possible re-export.
"""
import json, os, glob, re, html

EXPORT_DIR = os.path.join(os.path.dirname(__file__), "eyes")
OUT_DIR    = os.path.join(os.path.dirname(__file__), "corpus")
THREAD_DIR = os.path.join(OUT_DIR, "threads")


def slug(name, cid):
    s = re.sub(r"[^\w\-]+", "-", name.strip().lower()).strip("-")[:60]
    return f"{s or 'thread'}-{cid}"


def short_ts(ts):
    # "2025-03-24T18:36:06.548+00:00" -> "2025-03-24 18:36"
    return ts[:16].replace("T", " ") if ts else ""


def author_name(a):
    return a.get("nickname") or a.get("name") or a.get("id", "?")


def render_content(m):
    c = (m.get("content") or "").rstrip()
    # inline the text of any embeds (bot output, quoted pages, link previews)
    parts = []
    for e in m.get("embeds", []):
        bits = [e.get("title"), e.get("description")]
        for fld in e.get("fields", []):
            bits.append(f"{fld.get('name','')}: {fld.get('value','')}")
        txt = "\n".join(b for b in bits if b)
        if txt:
            parts.append("  [embed] " + txt.replace("\n", "\n  "))
    emb = ("\n" + "\n".join(parts)) if parts else ""
    return c + emb


def main():
    os.makedirs(THREAD_DIR, exist_ok=True)
    files = sorted(glob.glob(os.path.join(EXPORT_DIR, "*.json")))
    manifest = []
    att_rows = ["\t".join(["thread", "category", "msg_id", "timestamp", "author", "filename", "bytes", "url"])]
    tot_msg = tot_att = 0

    for f in files:
        d = json.load(open(f, encoding="utf-8"))
        ch, cat = d["channel"]["name"], d["channel"].get("category", "")
        cid = d["channel"]["id"]
        msgs = d.get("messages", [])
        authors = {}
        first_ts = last_ts = None
        att_count = 0

        lines = [f"# {ch}", f"", f"- category: {cat}", f"- channel id: {cid}",
                 f"- messages: {len(msgs)}", ""]
        lines.append("---\n")

        for m in msgs:
            ts = short_ts(m.get("timestamp"))
            if m.get("timestamp"):
                first_ts = first_ts or m["timestamp"]
                last_ts = m["timestamp"]
            au = author_name(m["author"])
            authors[au] = authors.get(au, 0) + 1
            mtype = m.get("type", "Default")

            head = f"[{ts}] {au}"
            if mtype != "Default":
                head += f"  ({mtype})"
            if m.get("isPinned"):
                head += "  \U0001F4CC"
            if m.get("timestampEdited"):
                head += "  (edited)"
            lines.append(head)

            body = render_content(m)
            if body:
                lines.append(body)

            for a in m.get("attachments", []):
                fn, sz, url = a.get("fileName", "?"), a.get("fileSizeBytes", 0), a.get("url", "")
                lines.append(f"  \U0001F4CE {fn} ({sz} B)  {url}")
                att_rows.append("\t".join(str(x) for x in [ch, cat, m.get("id"), ts, au, fn, sz, url]))
                att_count += 1

            rx = m.get("reactions", [])
            if rx:
                r = " ".join(f"{x['emoji'].get('code') or x['emoji'].get('name')}×{x['count']}" for x in rx)
                lines.append(f"  (react: {r})")
            lines.append("")

        out = os.path.join(THREAD_DIR, slug(ch, cid) + ".md")
        with open(out, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines))

        top_authors = sorted(authors.items(), key=lambda kv: -kv[1])[:8]
        manifest.append({
            "name": ch, "category": cat, "channel_id": cid,
            "messages": len(msgs), "attachments": att_count,
            "first": short_ts(first_ts), "last": short_ts(last_ts),
            "authors": len(authors),
            "top_authors": [{"name": a, "n": n} for a, n in top_authors],
            "file": os.path.relpath(out, OUT_DIR).replace("\\", "/"),
        })
        tot_msg += len(msgs); tot_att += att_count

    manifest.sort(key=lambda t: (t["category"], -t["messages"]))
    json.dump({"total_threads": len(manifest), "total_messages": tot_msg,
               "total_attachments": tot_att, "threads": manifest},
              open(os.path.join(OUT_DIR, "manifest.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    # human-readable index
    md = [f"# Eye-message Discord export — index",
          f"",
          f"{len(manifest)} threads, {tot_msg} messages, {tot_att} attachments (url-only).",
          f"Per-thread text in `threads/`. Attachment catalog in `attachments.tsv`.", ""]
    cur = None
    for t in manifest:
        if t["category"] != cur:
            cur = t["category"]
            md.append(f"\n## {cur}\n")
            md.append("| messages | att | dates | thread | file |")
            md.append("|---:|---:|---|---|---|")
        md.append(f"| {t['messages']} | {t['attachments']} | {t['first'][:10]}..{t['last'][:10]} "
                  f"| {t['name']} | [{t['file']}]({t['file']}) |")
    with open(os.path.join(OUT_DIR, "manifest.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(md))

    with open(os.path.join(OUT_DIR, "attachments.tsv"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(att_rows))

    print(f"threads={len(manifest)}  messages={tot_msg}  attachments={tot_att}")
    print(f"wrote {THREAD_DIR}\\*.md, manifest.json/md, attachments.tsv")


if __name__ == "__main__":
    main()
