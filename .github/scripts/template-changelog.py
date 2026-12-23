"""Prepend a changelog entry to the unRAID template after a new image is pushed.

Called by build-and-push.yml with OLD_RELEASE / NEW_RELEASE (userdocs tags such as
release-5.3.1_v2.1.3), OLD_FILEBOT / NEW_FILEBOT (versions such as 5.3.1)
and TEMPLATE_XML (path to qbittorrent-filebot.xml)."""

import datetime, os, pathlib, re, sys

# Old-format .last-version values ("v5.3.1") don't match and read as "unknown",
# which only makes the entry list both components.
def parse(tag):
    m = re.fullmatch(r"release-([0-9.]+)_v([0-9.]+)", tag)
    return m.groups() if m else (None, None)

old_qbt, old_lt = parse(os.environ["OLD_RELEASE"])
new_qbt, new_lt = parse(os.environ["NEW_RELEASE"])
lines = []
if new_qbt != old_qbt:
    lines.append(f"- Update Qbittorrent to v{new_qbt}")
if new_lt != old_lt:
    lines.append(f"- Update libtorrent to v{new_lt}")
if os.environ["NEW_FILEBOT"] != os.environ["OLD_FILEBOT"]:
    lines.append(f"- Update FileBot to v{os.environ['NEW_FILEBOT']}")
if not lines:
    sys.exit("Nothing changed between releases, refusing to write an empty entry")

path = pathlib.Path(os.environ["TEMPLATE_XML"])
xml = path.read_text()
if xml.count("<Changes>\n") != 1:
    sys.exit("Expected exactly one '<Changes>' line in the template")
# Separator line ("\t  ") mirrors the hand-written entries so the file stays uniform.
date = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
entry = f"### {date}\n" + "\n".join(lines) + "\n\t  \n"
path.write_text(xml.replace("<Changes>\n", "<Changes>\n" + entry, 1))
print(entry)
