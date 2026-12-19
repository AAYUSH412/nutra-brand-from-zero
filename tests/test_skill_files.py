"""Every skill must carry every file its SKILL.md and its reference files point to.

Skills are installed one folder at a time (npx skills add, Codex, Cursor), so a file that only
exists in another skill's folder is a broken reference for the user.
"""
import os
import re
import unittest

import _paths


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


SKILLS = os.path.join(_paths.ROOT, "plugins", "nutra-brand-from-zero", "skills")
PATH_RE = re.compile(r"(?<![\w/.-])((?:scripts|references|assets|spec|data)/[\w./-]*[\w-](?:\.[A-Za-z0-9]+)?/?)")
LINK_RE = re.compile(r"\]\(([^)#\s]+)\)")


def skill_dirs():
    return sorted(d for d in os.listdir(SKILLS) if os.path.isfile(os.path.join(SKILLS, d, "SKILL.md")))


class SkillFiles(unittest.TestCase):
    def test_paths_named_in_skill_md_exist(self):
        missing = []
        for s in skill_dirs():
            text = read(os.path.join(SKILLS, s, "SKILL.md"))
            for rel in set(PATH_RE.findall(text)):
                if not os.path.exists(os.path.join(SKILLS, s, rel.rstrip("/"))):
                    missing.append("%s/SKILL.md -> %s" % (s, rel))
        self.assertEqual(missing, [], "\n".join(missing))

    def test_links_inside_references_resolve(self):
        missing = []
        for s in skill_dirs():
            ref = os.path.join(SKILLS, s, "references")
            if not os.path.isdir(ref):
                continue
            for f in os.listdir(ref):
                if not f.endswith(".md"):
                    continue
                with open(os.path.join(ref, f), encoding="utf-8") as fh:
                    text = fh.read()
                for link in LINK_RE.findall(text):
                    if re.match(r"^[a-z]+:", link):
                        continue          # http(s), mailto
                    target = os.path.normpath(os.path.join(ref, link))
                    if not os.path.exists(target):
                        missing.append("%s/references/%s -> %s" % (s, f, link))
        self.assertEqual(missing, [], "\n".join(missing))

    def test_scripts_find_their_data(self):
        """A script that reads data/<file> must ship with that file in the same skill."""
        missing = []
        for s in skill_dirs():
            sd = os.path.join(SKILLS, s, "scripts")
            if not os.path.isdir(sd):
                continue
            for f in os.listdir(sd):
                if not f.endswith(".py"):
                    continue
                with open(os.path.join(sd, f), encoding="utf-8") as fh:
                    text = fh.read()
                for data in set(re.findall(r'"([\w-]+\.json)"', text)):
                    if data in ("label-content.json", "render-report.json", "seen.json", "watch.json"):
                        continue
                    if not os.path.exists(os.path.join(SKILLS, s, "data", data)) and f != "nutra_common.py":
                        missing.append("%s/scripts/%s reads data/%s" % (s, f, data))
            # nutra_common loads these when the skill's scripts call it
            if os.path.exists(os.path.join(sd, "nutra_common.py")):
                users = [x for x in os.listdir(sd) if x.endswith(".py") and x != "nutra_common.py"]
                needs_salts = any(re.search(r"load_salts|elemental_amount", read(os.path.join(sd, u))) for u in users)
                needs_annex = any(re.search(r"annexure", read(os.path.join(sd, u))) for u in users)
                if needs_salts and not os.path.exists(os.path.join(SKILLS, s, "data", "salts.json")):
                    missing.append("%s needs data/salts.json" % s)
                if needs_annex and not os.path.exists(os.path.join(SKILLS, s, "data", "annexure-i-botanicals.json")):
                    missing.append("%s needs data/annexure-i-botanicals.json" % s)
        self.assertEqual(missing, [], "\n".join(missing))


if __name__ == "__main__":
    unittest.main()
