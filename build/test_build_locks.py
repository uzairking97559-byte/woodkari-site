#!/usr/bin/env python3
"""Tests for the build locks in build.py (price = rate book, material vs 'look', picture unchanged since its pass).
Run: python3 build/test_build_locks.py . Writes only inside temporary folders; a build that should stop, stops before writing pages."""
import ast, csv, hashlib, os, re, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = open(os.path.join(HERE, "build.py"), encoding="utf-8").read()
WANT = {"price_faults", "material_faults", "changed_pictures", "RATE_CODE", "LOOK_RE", "SUBSTANCE_RE"}


def load():
    """Only the lock functions, without running the build."""
    nodes = []
    for n in ast.parse(SRC).body:
        name = getattr(n, "name", None) or (n.targets[0].id if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) else None)
        if name in WANT:
            nodes.append(n)
    ns = {"re": re, "os": os}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), "build.py", "exec"), ns)
    return ns


F = load()
row = lambda status, thok, cost: {"status": status, "thok_25": thok, "cost_rs": cost}


class Locks(unittest.TestCase):
    def test_price(self):
        rates = {"OW-03": row("tay", "299", "156"), "OW-01": row("prastav", "530", "422.4"), "RT-04": row("tay", "650", "")}
        self.assertEqual(F["price_faults"]({"OW-03": 299, "gold-flake-resin-tray": 650}, rates), [])
        self.assertEqual(len(F["price_faults"]({"OW-03": 150, "OW-01": 500, "gold-flake-resin-tray": 799}, rates)), 3)
        # a settled rate under the x 1.25 floor passes (D-935); under cost it still stops
        self.assertEqual(F["price_faults"]({"gold-flake-resin-tray": 650}, {"RT-04": row("tay", "650", "640.8")}), [])
        self.assertEqual(len(F["price_faults"]({"gold-flake-resin-tray": 650}, {"RT-04": row("tay", "650", "700")})), 1)

    def test_price_only_when_settled(self):  # F001: a rate that is not 'tay' is never printed, however high
        rates = {"OW-18": row("prastav", "640", "510"), "OW-25": row("prastav", "200", ""), "X": row("tay", "", "1")}
        self.assertEqual(len(F["price_faults"]({"OW-18": 700, "OW-25": 600, "X": 5, "NO-ROW": 9}, rates)), 4)

    def test_material(self):
        item = lambda name, material: {"code": "X", "name": name, "material": material}
        bad = [item("Small box with black marble and white checker", "Stone"), item("Rose quartz look photo frames", "Rose quartz stone"),
               item("Box with brown horn look", "Horn"), item("Pearl-look frame", "Mother-of-pearl")]
        good = [item("White marble-look tray", "Stone-look"), item("Box with horn look", "Horn look"),
                item("Pearl-look frame", "Mother-of-pearl look"), item("Bone inlay tray", "Bone inlay")]
        self.assertEqual(len(F["material_faults"](bad)), 4)
        self.assertEqual(F["material_faults"](good), [])

    def test_picture_changed(self):
        with tempfile.TemporaryDirectory() as d:
            put = lambda n, b: open(os.path.join(d, n), "wb").write(b)
            names = ("k.webp", "k-600.webp", "j.jpg")
            for n in names:
                put(n, b"passed " + n.encode())
            h = lambda n: hashlib.sha1(b"passed " + n.encode()).hexdigest()
            rows = [{"image_file": "k", "sha1": h("k.webp"), "sha1_600": h("k-600.webp")},
                    {"image_file": "j", "sha1_other": h("j.jpg")}]
            self.assertEqual(F["changed_pictures"](set(names), rows, d), [])
            for n in names:  # each file swapped on its own: same name, other picture
                put(n, b"another picture")
                self.assertEqual([x.split()[0] for x in F["changed_pictures"](set(names), rows, d)], [n])
                put(n, b"passed " + n.encode())

    def test_build_stops_on_wrong_rate_book(self):
        real = "/home/user/agency-research/businesses/woodkari/RATEBOOK.csv"
        rows = list(csv.DictReader(open(real, newline="", encoding="utf-8")))
        for r in rows:
            if r["code"] == "OW-03":
                r["thok_25"] = "1234"
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "r.csv")
            with open(p, "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
            out = subprocess.run([sys.executable, os.path.join(HERE, "build.py"), "."], cwd=ROOT,
                                 env=dict(os.environ, WK_RATEBOOK=p), capture_output=True, text=True)
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("OW-03: site Rs 299", out.stderr)


if __name__ == "__main__":
    unittest.main()
