"""Read a lab's record as a tree: goals, questions, experiments and builds, runs, results, and the decisions that shaped it.

Nothing here writes. Every state is worked out from what the files hold: a card carries no status.
"""
from __future__ import annotations

import datetime, glob, hashlib, json, math, os, re, subprocess

try:
    import tomllib
except ModuleNotFoundError:  # Python 3.10: the same parser, from PyPI
    import tomli as tomllib

import yaml

KINDS = ["decision", "agent", "result", "stuck", "doing"]  # a decision recorded, a choice of the agent's, a result, something in the way, what the agent is on now
CLOSES = ("agent", "result", "stuck")  # a later line of these kinds about the same card ends a `doing` line
SLOTS = {  # every slot a card has, with its word budget: a ceiling against sprawl, with room for a table or a numbered list
    "goal": (("Claim", 90), ("Example", 260), ("Approach", 340), ("Roles", 170), ("Vocabulary", 260)),
    "question": (("How we would know", 180), ("Example", 380), ("We expect", 70), ("Wrong if", 70), ("So far", 220)),
    "experiment": (("So far", 300), ("Compares", 300), ("Arms", 260), ("Cases", 120), ("Confirmed if", 150), ("Refuted if", 110), ("Outcomes", 260), ("Limits", 160), ("Found", 180), ("Means", 150)),
    "build": (("How it works", 200), ("Works when", 80)),
    "reading": (("Looks at", 120), ("Seen", 360), ("Suggests", 150)),
    "decision": (("Seen", 150), ("Options", 200), ("Recommendation", 80), ("Note", 60)),
}
OPTIONAL = {("experiment", "So far"), ("decision", "Note")}  # slots a card may leave out: one written before the kit had them is still whole
DECIDED = 150  # the word budget of what a decision says was decided and why, which `lab decide` writes
# What a reader who was not there needs under every title. A question's is its motivation, so it gets room.
DESCRIPTION = {"goal": 70, "question": 150, "experiment": 80, "build": 60, "reading": 70}
MISSION_LINE = re.compile(r"^- (\d{4}-\d\d-\d\d) (\d\d:\d\d) \| ([^|]+)$")  # a line of a mission's log
MISSION_BUDGET = {"description": 80, "Rules": 200}
MISSION_STATES = ("next", "current", "done", "stopped")  # a mission's `status:`; done and stopped are closed, and the file is kept
STEPS = ("experiment", "build", "reading")
# One set of states for every goal, question and step (the model, section 1). A type uses only those it can be in. On
# done, a question carries its answer (yes, no or mixed for a test, found for an estimate) and an experiment its outcome (confirmed, refuted, unclear or
# void) as its label.
STATES = ("open", "waiting", "running", "parked", "done", "replaced", "dropped")
ANSWERS = ("yes", "no", "mixed", "found")
KINDS_OF_QUESTION = {"test": ("yes", "no", "mixed"), "estimate": ("found",)}  # what each kind of question may be answered
CLOSED = ("done", "replaced", "dropped")  # a step in one of these will not move again  # what sits under a question: a locked comparison, something made, a look at what already exists
READS = ("", "percent", "points")  # how a result's value reads on a page
BEFORE = ("Compares", "Arms", "Cases", "Confirmed if", "Refuted if", "Outcomes", "Limits")  # what an experiment says before it runs: its plan, which So far, Found and Means are not part of
ROLES = {"answer": "The answer", "readable": "The answer can be read only if", "counts": "The answer counts only if"}  # what a confirmed-if bar is there for
LINE = re.compile(r"^(?:(?P<role>answer|readable|counts):\s*)?(?P<say>.+?)\s*\(`(?P<name>[A-Za-z][\w.-]*)\s*(?P<op><=|>=|<|>)\s*(?P<num>-?\d+(?:\.\d+)?)`\)$")
NAMED = re.compile(r"\{(?:(G\d+\.Q\d+\.\d+):)?([A-Za-z][\w.-]*?)\}")  # a result named on a card: {name}, or {G1.Q1.2:name} from elsewhere
OPS = {"<": lambda a, b: a < b, "<=": lambda a, b: a <= b, ">": lambda a, b: a > b, ">=": lambda a, b: a >= b}
OPPOSITE = {"<": ">=", ">=": "<", "<=": ">", ">": "<="}
CLOCK = re.compile(r"^\d\d:\d\d$")
DAY = re.compile(r"^\d{4}-\d\d-\d\d$")
RUN_ID = re.compile(r"^\d{8}-\d{4}_G\d+\.Q\d+\.\d+_[a-z0-9]{4}$")  # <date>-<time>_<experiment>_<four characters>
# runs.tsv, beside the lock: one row when a run starts, one when it ends (its exit and its seal), or one that declares
# it lost (what it used, and why). A file written before `used` and `note` existed has the first six columns.
LEDGER = ("run", "kind", "what", "at", "exit", "seal", "used", "note")
WORKING_COPY = "WORKING-COPY"
COLUMNS = {"results.tsv": ("name", "label", "value", "reads", "versus", "command"), "reviews.tsv": ("date", "stage", "verdict", "by", "of", "note"),
           "struck.tsv": ("decision", "title", "date", "why")}
# A results review that passed rows changed after an earlier one passed them ends its note with this, naming the
# earlier review by its `of` (`lab review ... --supersedes`): the rows the earlier one read are then held no more.
SUPERSEDES = "Supersedes the results review of {}."
SUPERSEDING = re.compile(r"Supersedes the results review of ([0-9a-f]{16})\.$")


def superseded(reviews):
    """The `of` of each results review that a later passing results review supersedes."""
    found = (SUPERSEDING.search((r.get("note") or "").rstrip()) for r in reviews if r.get("stage") == "results" and r.get("verdict") == "pass")
    return {m.group(1) for m in found if m}


HASH = 2  # how a folder is hashed in the locks and runs made now; one without the marker was made with the first way
NUMBER = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?")
LISTS = {"goal": ("see",), "question": ("needs", "see"), "experiment": ("needs", "uses", "see"), "build": ("needs", "commits", "tests", "see"),
         "reading": ("needs", "see"), "decision": ("about", "holds", "parks", "unparks", "drops", "order", "folds", "see")}  # the front matter keys that hold a list
TEXTS = ("title", "asks", "kind", "from", "replaces", "because", "cost", "waiting_on", "dropped", "answered")  # and those that hold one value


def complement(a, b):
    """Whether two lines test the same result against the same number from opposite sides: one bar, said twice."""
    return bool(a.get("test") and b.get("test")) and a["name"] == b["name"] and a["num"] == b["num"] and OPPOSITE[a["op"]] == b["op"]


def first_sentence(text, least=8):
    """The opening of a text: its first sentence, and the next ones while it is still too short to say anything."""
    out = ""
    for part in re.split(r"(?<=[.!?])\s+(?=[A-Z(])", flat(text)):
        out = (out + " " + part).strip()
        if len(out.split()) >= least:
            break
    return out


def bare(text):
    """Card prose as plain text, for where nothing is drawn: a link is its words, and emphasis is dropped."""
    text = re.sub(r"\[([^\]\n]+)\]\([^)\s]+\)", r"\1", str(text or ""))
    return re.sub(r"\*\*([^*\n]+)\*\*", r"\1", text)


def items(text):
    """The items of a slot written as a list, each with its continuation lines joined."""
    out = []
    for raw in str(text or "").splitlines():
        raw = raw.strip()
        if raw.startswith("- "):
            out.append(raw[2:].strip())
        elif raw and out:
            out[-1] += " " + raw
    return out


def moment(text):
    """A recorded day or time as a UTC datetime, or None."""
    text = str(text or "").strip()
    if text[-1:] in ("Z", "z"):
        text = text[:-1] + "+00:00"  # git and others write UTC as Z, which Python before 3.11 does not read
    try:
        d = datetime.datetime.fromisoformat(text if len(text) > 10 else text + "T00:00:00")
    except ValueError:
        return None
    return d if d.tzinfo else d.replace(tzinfo=datetime.timezone.utc)


def day(value):
    """A recorded day as `2026-01-02`, or "" when it is not one."""
    text = value.isoformat() if isinstance(value, (datetime.date, datetime.datetime)) else str(value or "").strip()
    return text[:10] if DAY.match(text[:10]) and moment(text[:10]) else ""


def amount(value):
    """Whether a value is an amount of a resource: a number, finite and not negative."""
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value) and value >= 0


def read(path, problems=None, where=None):
    """A file's text, with its line ends read as plain newlines and a byte-order mark left out. What cannot be read (a
    folder or a broken link where a file belongs, bytes that are not UTF-8) is a problem, and nothing stops on it."""
    try:
        data = open(path, "rb").read()
    except OSError as err:
        if problems is not None:
            problems.append(f"files: {where or path}: cannot be read as a file ({err.__class__.__name__})")
        return ""
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        if problems is not None:
            problems.append(f"files: {where or path}: is not UTF-8 text")
        text = data.decode("utf-8", errors="replace")
    return text.lstrip("\ufeff").replace("\r\n", "\n")


def split(text):
    """A card's front matter and its body. The front matter sits between the first two lines that are exactly `---`,
    so a `---` inside a title or a slot is text like any other."""
    lines = text.split("\n")
    if lines[0].rstrip() != "---":
        raise ValueError("a card opens with ---")
    for i in range(1, len(lines)):
        if lines[i].rstrip() == "---":
            return "".join(l + "\n" for l in lines[1:i]), "\n".join(lines[i + 1:])
    raise ValueError("the front matter is not closed by ---")


def join(fm, body):
    return "---\n" + fm + "---\n" + body


def symlinks(folder):
    """Every symbolic link under a folder. A link's target is outside what a hash of the folder covers."""
    out = []
    for top, dirs, files in os.walk(folder):
        out += [os.path.relpath(os.path.join(top, n), folder) for n in dirs + files if os.path.islink(os.path.join(top, n))]
    return sorted(out)


def compiled(folder):
    """Every `.pyc` file under a folder that is not inside a `__pycache__`. Python imports such a file as it would the
    script of the same name, and no hash of the folder covers it."""
    out = []
    for top, dirs, files in os.walk(folder):
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        out += [os.path.relpath(os.path.join(top, n), folder) for n in files if n.endswith(".pyc")]
    return sorted(out)


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def text_hash(text):
    return hashlib.sha256(text.encode()).hexdigest()


def cache_root(root):
    """One key for a lab across every git worktree of its repository on this machine: the primary checkout's path when
    their common `.git` sits under it, else the common git folder and the lab's path inside the repository, or
    `realpath(root)` outside git."""
    try:
        p = subprocess.run(["git", "-C", root, "rev-parse", "--git-common-dir", "--show-prefix"], capture_output=True, text=True, errors="replace")
    except OSError:
        return os.path.realpath(root)
    lines = p.stdout.replace("\r\n", "\n").split("\n") if p.returncode == 0 else []
    if len(lines) >= 2 and lines[0]:
        common = os.path.realpath(os.path.join(root, lines[0]))
        prefix = lines[1].strip("/")
        if os.path.basename(common) == ".git":
            base = os.path.dirname(common)
            return os.path.realpath(os.path.join(base, prefix)) if prefix else base
        return f"{common}\0{prefix}"
    return os.path.realpath(root)


def _kept_file(kind, root):
    return os.path.join(os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache"), "lab-kit", kind,
                        text_hash(cache_root(root))[:32] + ".json")


def kept(kind, root):
    """What this machine checked before and found sound, of one kind, for one lab: a set of keys, each a hash of what
    was checked as it was. `lab check --again` (LAB_CHECK_AGAIN) starts from nothing. Returns the set to add to, and
    the set as read, so it is written back only when it grew."""
    if os.environ.get("LAB_CHECK_AGAIN"):
        return set(), None
    try:
        found = set(json.load(open(_kept_file(kind, root))))
    except (OSError, ValueError, TypeError):
        found = set()
    return set(found), found


def keep(kind, root, keys, was):
    if keys == was:
        return
    path = _kept_file(kind, root)
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path + ".tmp", "w") as f:
            json.dump(sorted(keys), f)
        os.replace(path + ".tmp", path)
    except OSError:
        pass  # no place to keep it: it is checked again next time


def tree_hash(folder, how=HASH, cache=False):
    """One hash over a folder: every file's path and bytes, each preceded by its length, so that no two folders give
    the same hash. The first way (`how` 1: the path, a newline, the bytes) is kept to verify what was made with it.
    What Python leaves when it imports a script is not part of the folder, in either way: a `__pycache__` folder with
    everything under it, and a `*.pyc` file wherever it sits. With `cache` those are hashed too, which is what
    lab-kit 1.0.0 did: kept only to verify a plan that 1.0.0 locked or ran while such files sat in it."""
    h, walked = hashlib.sha256(), []
    for root, dirs, files in os.walk(folder):
        dirs[:] = [d for d in dirs if cache or d != "__pycache__"]  # as the walk goes: sorting the walk first would read them all
        walked.append((root, files))
    for root, files in sorted(walked):
        for name in sorted(f for f in files if cache or not f.endswith(".pyc")):
            p = os.path.join(root, name)
            path, data = os.path.relpath(p, folder).encode(), open(p, "rb").read()
            h.update(path + b"\n" + data if how == 1 else len(path).to_bytes(8, "big") + path + len(data).to_bytes(8, "big") + data)
    return h.hexdigest()


def seal_of(record):
    return hashlib.sha256(json.dumps({k: v for k, v in record.items() if k != "seal"}, sort_keys=True).encode()).hexdigest()


def question_kind(q):
    """A question's kind: a test, answered yes, no or mixed, unless its card says it is an estimate, answered found."""
    return str(q.get("kind") or "test")


def flat(text):
    return " ".join(str(text).split())


def parse(text):
    """A card is front matter, a description (the paragraph before the first slot), and `## Slot` sections. Slots keep their line breaks."""
    fm, body = split(text)
    slots = {k.strip(): v.strip() for k, v in re.findall(r"^## (.+?)\n(.*?)(?=^## |\Z)", body, flags=re.S | re.M)}
    return yaml.safe_load(fm) or {}, slots, flat(re.split(r"^## ", body, maxsplit=1, flags=re.M)[0])


def card(path):
    return parse(read(path))


def table(text, columns=(), problems=None, where=""):
    """The rows of a tab-separated file, each as {column: text}. A field is one line's text between two tabs. One that a
    spreadsheet wrapped in double quotes, with each quote inside written twice, is read without them; any other quote is
    a character like any other, so a label that opens with one breaks nothing. A row that does not have the header's
    columns is a problem, and is read as far as it goes."""
    def field(f):
        inner = f[1:-1]
        return inner.replace('""', '"') if len(f) >= 2 and f[0] == f[-1] == '"' and '"' not in inner.replace('""', "") else f
    rows = [[field(f) for f in line.split("\t")] for line in text.split("\n") if line.strip()]  # a line ends at a newline and nowhere else
    said = problems.append if problems is not None else (lambda _: None)
    if not rows:
        return []
    head = [h.strip() for h in rows[0]]
    missing = [c for c in columns if c not in head]
    if missing:
        said(f"files: {where}: its first row names the columns, and {', '.join(missing)} {'is' if len(missing) == 1 else 'are'} not among them")
    out = []
    for n, r in enumerate(rows[1:], 2):
        if len(r) != len(head):
            said(f"files: {where}: row {n} has {len(r)} columns, and the header has {len(head)}")
        out.append({**{c: "" for c in columns}, **dict(zip(head, r))})
    return out


def tsv(path, problems=None, where=""):
    return table(read(path, problems, where), COLUMNS.get(os.path.basename(path), ()), problems, where) if os.path.lexists(path) else []


def number(text):
    text = str(text).strip()  # plain digits only: not 1_0, not digits of another script, not nan or inf
    v = float(text) if NUMBER.fullmatch(text) else None
    return v if v is not None and math.isfinite(v) else None


def shown(row):
    """A result's value as a page shows it, the way its row says it reads: a share as a percentage, a difference in points."""
    reads, v = row.get("reads") or "", row["num"]
    if v is None or reads not in ("percent", "points"):
        return row["value"]
    text = f"{abs(v) * 100:.1f}".rstrip("0").rstrip(".")
    if reads == "percent":
        return ("\u2212" if v < 0 else "") + text + "%"
    sign = str(row["value"]).strip()[:1] if str(row["value"]).strip()[:1] in "+-" and float(text) != 0 else ""  # a difference keeps its sign, a distance has none
    return sign.replace("-", "\u2212") + text + (" point" if text == "1" else " points")


def ends(rows, row):
    """The ends of a result's interval: the rows named `<name>.low` and `<name>.high`, when the experiment has them."""
    by = {r["name"]: r for r in rows}
    return by.get(row["name"] + ".low"), by.get(row["name"] + ".high")


def is_end(rows, row):
    """Whether a row is the end of another row's interval, and so is shown with it."""
    names = {r["name"] for r in rows}
    return any(row["name"].endswith(e) and row["name"][: -len(e)] in names for e in (".low", ".high"))


def shown_with_interval(rows, row):
    """A result as a page shows it: its value, and its interval when the experiment recorded one."""
    low, high = ends(rows, row)
    bare = lambda r: shown(r).replace(" points", "").replace(" point", "")
    if low and high:
        return f"{shown(row)} ({bare(low)} to {bare(high)})"
    if high:
        return f"{shown(row)} (interval up to {bare(high)})"
    if low:
        return f"{shown(row)} (interval from {bare(low)})"
    return shown(row)


def alive(pid):
    try:
        os.kill(int(pid), 0)
        return True
    except (OSError, TypeError, ValueError):
        return False


def code_head(lab):
    """The commit the code repository is at, or None."""
    import subprocess
    code = os.path.join(lab.root, lab.cfg["code"]) if lab.cfg.get("code") else lab.root
    return subprocess.run(["git", "-C", code, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip() or None


def find_root(start=None):
    d = os.path.abspath(start or os.getcwd())
    while True:
        if os.path.exists(os.path.join(d, "lab.toml")):
            return d
        if d == os.path.dirname(d):
            raise SystemExit("no lab.toml here or above: this is not a lab")
        d = os.path.dirname(d)


class Lab:
    def __init__(self, root=None):
        self.root = find_root(root)
        self.problems = []  # what could not be read as the model says; `lab check` reports them
        self.cfg = self._toml("lab.toml", "files")
        for key in ("name", "title", "library", "store", "store_host", "code", "code_url"):
            if key in self.cfg and not isinstance(self.cfg[key], str):
                self.problems.append(f"files: lab.toml: `{key}` is a text")
                del self.cfg[key]
        self.cfg.setdefault("name", os.path.basename(self.root))
        # The store holds `runs/` and `.incoming/`. With no `store:` it is the lab itself. Elsewhere, the lab's
        # `runs` is a link to `<store>/runs`, and a run is written under `.lab/running/` until it is moved there.
        self.store_root = os.path.normpath(os.path.join(self.root, self.cfg["store"])) if self.cfg.get("store") else self.root
        self.store = os.path.join(self.root, "runs")
        # A working copy holds only the runs this machine sealed or fetched; the full store keeps every run elsewhere.
        # It is marked by a file WORKING-COPY in it (`lab run` writes one when it makes the store inside the lab).
        self.working_copy = os.path.isfile(os.path.join(self.store_root, WORKING_COPY))
        self.running = os.path.join(self.root, ".lab", "running")
        self.resources = self._resources()
        self.lines = self._log()
        self.glossary = self._glossary()
        self.goals, self.nodes = self._tree(), {}
        self.questions = [q for g in self.goals for q in g["questions"]]
        self.items = [x for q in self.questions for x in q["items"]]
        self.experiments = [x for x in self.items if x["type"] == "experiment"]
        self.builds = [x for x in self.items if x["type"] == "build"]
        self.readings = [x for x in self.items if x["type"] == "reading"]
        self.decisions = self._decisions()
        self.struck = self._struck()
        self.missions = self._missions()
        for n in self.goals + self.questions + self.items + self.decisions:
            n["title"], n["description"] = flat(n.get("title") or n["id"]), flat(n.get("description") or "")
            if n["type"] == "question":  # the question in full; a card without `asks:` has it as its title
                n["asks"] = flat(n.get("asks") or n["title"])
            n["label"] = None  # on done: a question's answer, an experiment's outcome
            self.nodes[n["id"]] = n
        for d in self.decisions:  # a settled decision drops what it lists under `drops:`, whatever the card says
            for ident in d["drops"] if d["state"] == "done" else []:
                n = self.nodes.get(ident)
                if n and (n["type"] in STEPS or n["type"] == "question") and not n.get("dropped"):
                    n["dropped"], n["dropped_by"] = f"{d['id']} {d['title']}", d["id"]
        self.runs = self._runs()
        for x in self.experiments:
            mine = sorted((r for r in self.runs if r.get("experiment") == x["id"]), key=lambda r: (str(r.get("started")), r["id"]))  # in the order they started
            x["trials"], x["runs"] = [r for r in mine if r["kind"] == "trial"], [r for r in mine if r["kind"] != "trial"]
            x["finished"] = next((r for r in x["runs"] if r["state"] == "finished"), None)  # the only source of its results
        self.folded = {str(f): d["id"] for d in self.decisions for f in d["folds"]}  # a draft folded into another decision, by its old id
        self.held = {"from": {}, "granted": {}, "orders": {}}  # what git holds about where things came from: see history.held_scope
        try:
            from . import history
            self.held = history.held_scope(self)
        except Exception as err:  # a lab outside git, or a git that cannot be read: today's files say it all
            self.held["error"] = str(err)
        for d in self.decisions:  # a settled decision is a draft until something acts on it; from then on it is locked
            d["settled_at"] = self.settled_at(d["id"], d["decided"]) if d["state"] == "done" else None
            d["acts"] = self.acts(d["id"], d["order"], d["settled_at"]) if d["settled_at"] else []
            d["acted"] = d["acts"][0][0] if d["acts"] else None
            d["locked"] = bool(d["acts"])
        self.results = {}
        for x in self.experiments:
            for row in x["results"]:
                self.results[row["ref"]] = row
        for q in self.questions:
            q["state"] = self._question_state(q)
        self.reach = self._reach()
        for x in self._in_order():  # a step after everything it needs, wherever that sits in the tree
            x["state"], x["next"], x["mine"] = {"build": self._build_state, "reading": self._reading_state, "experiment": self._experiment_state}[x["type"]](x)
        for x in self.experiments:  # a done experiment's label is its outcome
            x["label"] = x["outcome"] if x["state"] == "done" else None
        for row in self.results.values():  # a number may be used on a card once its experiment is reviewed, and until it is replaced
            x = self.nodes[row["experiment"]]
            row["usable"] = x["reviewed"] and x["state"] not in ("replaced", "dropped")

    # ---------------------------------------------------------------- reading

    def rel(self, path):
        return os.path.relpath(path, self.root)

    def _toml(self, name, check="resources"):
        path = f"{self.root}/{name}"
        try:
            return tomllib.loads(read(path, self.problems, name)) if os.path.lexists(path) else {}
        except tomllib.TOMLDecodeError as err:
            self.problems.append(f"{check}: {name}: cannot be read ({err})")
            return {}

    def _resources(self):
        """Each resource as its table says. What is not written as the model says is a problem, and is left out."""
        out = {}
        for name, r in self._toml("resources.toml").items():
            bad = lambda what: self.problems.append(f"resources: resources.toml: {name}: {what}")
            if not isinstance(r, dict):
                bad("a resource is a table, `[name]`, that says what it is in `what`")
                continue
            r = dict(r)
            if not isinstance(r.get("rules", []), list):
                bad("`rules` is a list of sentences")
                r["rules"] = []
            if "per_run" in r and not (amount(r["per_run"]) and r["per_run"] > 0):
                bad("`per_run` is an amount: a number above zero")
                del r["per_run"]
            if "granted" in r and not amount(r["granted"]):
                bad("`granted` is an amount: a number")
                del r["granted"]
            for key in ("from", "retired", "unit"):
                if key in r and not isinstance(r[key], str):
                    bad(f"`{key}` is a text" + (": the decision that set its amounts, as \"D1\"" if key == "from" else ""))
                    del r[key]
            out[str(name)] = r
        return out

    def _card(self, path, kind):
        where = self.rel(path)
        bad = lambda what: self.problems.append(f"cards: {where}: {what}")
        try:
            fm, slots, lead = parse(read(path, self.problems, where))
        except Exception as err:
            bad(f"cannot be read as front matter and slots ({err.__class__.__name__})")
            return {}, {}
        if not isinstance(fm, dict):
            bad("its front matter is not a list of `key: value` lines")
            fm = {}
        fm = {str(k): v for k, v in fm.items()}
        if "description" in fm:
            bad("the description is the paragraph under the front matter, not a `description:` field")
        fm["description"] = lead
        for key in ("id", "status", "state", "outcome"):
            if key in fm:
                bad(f"writes `{key}:`, which is worked out from the record")
                fm.pop(key)
        scalar = lambda v: isinstance(v, (str, int, float, datetime.date)) and not isinstance(v, bool)
        for key in LISTS[kind]:  # one value is a list of one; anything else that is not a list is a problem
            v = fm.get(key)
            items = [] if v is None else [v] if scalar(v) else v if isinstance(v, list) else None
            if items is None or not all(scalar(i) for i in items):
                bad(f"`{key}:` is a list, such as `{key}: [a, b]`")
                items = [i for i in (items or []) if scalar(i)]
            fm[key] = [str(i) for i in items]
        for key in TEXTS:
            if key in fm and fm[key] is not None and not isinstance(fm[key], (str, int, float, bool, datetime.date)):
                bad(f"`{key}:` holds one value, not a list")
                fm.pop(key)
            elif fm.get(key) is not None:
                fm[key] = str(fm[key])
        if kind == "experiment":
            over = fm.get("override")
            if over is not None and not isinstance(over, dict):
                bad("`override:` is `{resource: cap}`")
            fm["override"] = {}
            for name, cap in (over if isinstance(over, dict) else {}).items():
                if amount(cap):
                    fm["override"][str(name)] = cap
                else:
                    bad(f"override {name}: an override is a cap on a resource the experiment uses, as a number")
        if kind == "decision":
            raised = day(fm.get("date"))
            if not raised:
                bad("`date:` is the day the decision was raised, as 2026-01-02")
            fm["date"] = raised
            done = fm.get("decided")
            if done is not None and not (isinstance(done, dict) and day(done.get("date")) and str(done.get("with") or "").strip()):
                bad("`decided:` holds when and with whom, `{date: 2026-01-02, with: <name>}`, and is written by `lab decide`")
            fm["decided"] = {"date": day(done.get("date")), "with": str(done.get("with") or "")} if isinstance(done, dict) else None
            fm["decided_as_written"] = done
        return fm, slots

    def _log(self):
        lines, today, path = [], None, f"{self.root}/log.md"
        if not os.path.lexists(path):
            return lines
        for n, raw in enumerate(read(path, self.problems, "log.md").split("\n"), 1):
            if raw.startswith("## "):
                today = day(raw[3:]) if DAY.match(raw[3:].strip()) else None
                if not today:
                    self.problems.append(f"log: log.md line {n}: a heading is a day, `## 2026-01-02`; the lines under {raw.strip()!r} are not read")
            elif raw.startswith("#"):
                self.problems.append(f"log: log.md line {n}: the only headings are days, `## 2026-01-02`")
            elif raw.startswith("- ") and today:
                parts = [p.strip() for p in raw[2:].split("|")]
                time = parts.pop(0) if parts and CLOCK.match(parts[0]) and parts[0][:2] < "24" and parts[0][3:] < "60" else ""  # lines written before the kit kept the time have none
                if len(parts) < 3 or len(parts) > 4:
                    self.problems.append(f"log: log.md line {n}: a line is `- time | about | kind | what happened | so what`, under a `## date`, and holds no other |")
                    if len(parts) < 3:
                        continue
                    parts = parts[:3] + [" / ".join(parts[3:])]
                parts += [""] * (4 - len(parts))
                lines.append({"day": today, "time": time, "at": f"{today}T{time}:00+00:00" if time else today, "about": parts[0], "kind": parts[1], "what": parts[2], "so": parts[3], "line": n})
            elif raw.startswith("- "):
                if today is None and not any(p.startswith("log: log.md") for p in self.problems):
                    self.problems.append(f"log: log.md line {n}: a line is `- time | about | kind | what happened | so what`, under a `## date`")
        return lines

    def _glossary(self):
        out, group, path = [], None, f"{self.root}/GLOSSARY.md"
        if not os.path.lexists(path):
            return out
        for block in re.split(r"^(?=#{1,2} )", read(path, self.problems, "GLOSSARY.md"), flags=re.M):
            if block.startswith("# "):
                group = block[2:].strip()
            elif block.startswith("## "):
                head, _, rest = block[3:].partition("\n")
                code, avoid, see, example, also = (re.search(rf"^- {key}: (.+)$", rest, flags=re.M) for key in ("code", "avoid", "see", "example", "also"))
                definition = " ".join(l for l in rest.split("\n") if l.strip() and not l.startswith("- ")).strip()
                out.append({"term": head.strip(), "group": group, "definition": definition, "code": code.group(1).strip("` ") if code else "",
                            "avoid": [w for w in (w.strip("` ") for w in re.split(r"[,;]", avoid.group(1))) if w] if avoid else [], "see": see.group(1).strip("` ") if see else "", "example": example.group(1).strip() if example else "", "also": [w.strip("` ") for w in also.group(1).split(",") if w.strip()] if also else []})
        return out

    def vocabulary(self, goal):
        """The names a goal's Vocabulary lists, each with its glossary entry (None when the glossary lacks it) and whether
        it was written the old way, with a meaning after a colon. The meaning is never read: only the glossary defines."""
        by = {g["term"].lower(): g for g in self.glossary}
        out = []
        for item in items(goal["slots"].get("Vocabulary", "")):
            name, colon, _ = item.partition(":")
            out.append({"name": name.strip(), "entry": by.get(name.strip().lower()), "old": bool(colon)})
        return out

    def _lines(self, text):
        """The lines of a Confirmed if or Refuted if slot: a sentence, and the one result it tests."""
        out = []
        for raw in text.splitlines():
            raw = raw.strip()
            if not raw.startswith("- "):
                if raw and out:
                    out[-1]["raw"] += " " + raw
                continue
            out.append({"raw": raw[2:].strip()})
        for l in out:
            m = LINE.match(flat(l["raw"]))
            l.update({"role": m.group("role"), "say": m.group("say"), "name": m.group("name"), "op": m.group("op"), "num": float(m.group("num")),
                      "test": f"{m.group('name')} {m.group('op')} {m.group('num')}"} if m else {"role": None, "say": re.sub(r"^(answer|readable|counts):\s*", "", flat(l["raw"])), "test": None})
        return out

    def _numbered(self, pattern, name, taken, what):
        """The cards a pattern finds, in the order of their numbers: (number, path). A folder whose name does not give a
        number is a problem and is not read; so is a second folder with a number already taken."""
        found = []
        for path in sorted(glob.glob(pattern)):
            m = re.search(name, path)
            if not m:
                self.problems.append(f"tree: {self.rel(path)}: its folder or file is named `{what}`, with a number; it is not read")
            else:
                found.append((int(m.group(1)), path))
        out = []
        for n, path in sorted(found):
            if n in taken:
                self.problems.append(f"tree: {self.rel(path)}: its name gives the number {n}, which {self.rel(taken[n])} already has; it is not read")
            else:
                taken[n] = path
                out.append((n, path))
        return out

    def _json(self, path):
        try:
            return json.loads(read(path, self.problems, self.rel(path)))
        except ValueError:
            return None

    def _lock(self, path):
        """An experiment's lock. One that cannot be read still locks: it is a problem, never a licence to lock again."""
        v = self._json(path)
        ok = isinstance(v, dict) and isinstance(v.get("card"), str) and isinstance(v.get("locked"), str) and moment(v["locked"]) and isinstance(v.get("trials", []), list)
        if not ok:
            self.problems.append(f"locks: {self.rel(path)}: cannot be read as a lock: when it was locked, the hash of what the experiment demands, the hash of plan/, and its trial runs")
            return {"locked": "", "commit": None, "card": None, "plan": None, "uses": None, "hash": 1, "trials": [], "unreadable": True}
        made = "kit" in v  # a lock this kit made says so, and holds all of what follows; an older one holds what it holds
        uses = v.get("uses") if isinstance(v.get("uses"), list) and all(isinstance(i, str) for i in v["uses"]) else None
        plan = v.get("plan") if isinstance(v.get("plan"), str) else None
        if made and (plan is None or uses is None or v.get("hash") != HASH or not isinstance(v["kit"], str)):
            self.problems.append(f"locks: {self.rel(path)}: is not the lock `lab lock` wrote: it holds the hash of plan/ (`plan`), the resources the experiment uses (`uses`) and how they were hashed (`hash`)")
        return {**v, "plan": plan, "uses": uses, "hash": HASH if v.get("hash") == HASH else 1, "trials": [str(i) for i in v.get("trials", []) if isinstance(i, (str, int))]}

    def _ledger(self, xdir):
        """What runs.tsv says of an experiment's runs, by run: its kind, when it started, and once it ended, how and with
        which seal; or that it was declared lost, with what it used and why."""
        path, out = f"{xdir}/runs.tsv", {}
        where = self.rel(path)
        if not os.path.lexists(path):
            return out
        rows = [line.split("\t") for line in read(path, self.problems, where).split("\n") if line.strip()]
        if rows and (len(rows[0]) < 6 or tuple(rows[0]) != LEDGER[:len(rows[0])]):
            self.problems.append(f"runs: {where}: its first row names the columns: {', '.join(LEDGER)}")
        for r in rows[1:]:
            row = dict(zip(LEDGER, r + [""] * (len(LEDGER) - len(r))))
            run, what = row["run"], row["what"]
            if len(r) < 6 or len(r) > len(LEDGER) or not RUN_ID.match(run) or row["kind"] not in ("run", "trial") or what not in ("started", "ended", "lost", "amended", "used") or not moment(row["at"]):
                self.problems.append(f"runs: {where}: the row for {run[:40]!r} is not `run, kind, started|ended|lost|amended|used, time, exit, seal, used, note`")
                continue
            e = out.setdefault(run, {"id": run, "kind": row["kind"], "started": None, "ended": None, "exit": None, "seal": None, "lost": "", "used": None, "amended": None})
            if what == "amended":
                try:
                    used = json.loads(row["used"]) if row["used"] else {}
                except ValueError:
                    used = None
                if e["amended"] or not e["ended"] or e["lost"] or e["kind"] != row["kind"]:
                    self.problems.append(f"runs: {where}: {run} is amended twice, or before it ended, or after it was declared lost")
                elif not flat(row["note"]) or not re.fullmatch(r"[0-9a-f]{64}", row["seal"]) or not isinstance(used, dict) or not used or not all(amount(v) for v in used.values()):
                    self.problems.append(f"runs: {where}: {run} is amended with no reason, no seal, or a use that is not `{{\"<resource>\": <amount>}}`")
                else:
                    e["amended"] = {"at": row["at"], "seal": row["seal"], "used": used, "why": flat(row["note"])}
            elif what == "used":  # what an older run used, read from its sealed folder once and kept in git (`lab runs keep-used`)
                used = self._ledger_used(row["used"])
                if not e["ended"] or e["lost"] or e["used"] is not None or row["seal"] != e["seal"] or e["kind"] != row["kind"] or used is None:
                    self.problems.append(f"runs: {where}: {run}: a `used` row comes once, after the run ended, with its seal and `{{\"<resource>\": <amount>}}`")
                else:
                    e["used"] = used
            elif (what == "started" and e["started"]) or (what != "started" and e["ended"]) or e["kind"] != row["kind"]:
                self.problems.append(f"runs: {where}: {run} is listed twice as {'started' if what == 'started' else 'ended'}")
            elif what == "started":
                e["started"] = row["at"]
            elif what == "lost":
                try:
                    used = json.loads(row["used"]) if row["used"] else {}
                except ValueError:
                    used = None
                if not flat(row["note"]) or not isinstance(used, dict) or not all(amount(v) for v in used.values()):
                    self.problems.append(f"runs: {where}: {run} is declared lost with no reason, or with a use that is not `{{\"<resource>\": <amount>}}`")
                    used = {}
                e.update(ended=row["at"], exit=-1, lost=flat(row["note"]) or "no reason given", used=used)
            else:
                if not re.fullmatch(r"-?[0-9]+", row["exit"]) or not re.fullmatch(r"[0-9a-f]{64}", row["seal"]):
                    self.problems.append(f"runs: {where}: {run} ended with the exit {row['exit']!r} and the seal {row['seal'][:12]!r}: a number, and a hash")
                    continue
                used = self._ledger_used(row["used"]) if row["used"] else None
                if row["used"] and used is None:
                    self.problems.append(f"runs: {where}: {run} ended with a use that is not `{{\"<resource>\": <amount>}}`")
                e.update(ended=row["at"], exit=int(row["exit"]), seal=row["seal"], used=used)
        return out

    @staticmethod
    def _ledger_used(text):
        """What a runs.tsv row says a run used, `{"<resource>": <amount>}`, or None when it says no such thing."""
        try:
            used = json.loads(text)
        except ValueError:
            return None
        return used if isinstance(used, dict) and all(isinstance(k, str) and amount(v) for k, v in used.items()) else None

    def _tree(self):
        goals = []
        for gn, gp in self._numbered(f"{self.root}/goals/*/goal.md", r"/G(\d+)-[^/]+/goal\.md$", {}, "G<n>-<name>"):
            gdir, gid = os.path.dirname(gp), f"G{gn}"
            fm, gslots = self._card(gp, "goal")
            goal = {"title": gid, "description": "", "see": [], **fm, "id": gid, "type": "goal", "slots": gslots, "path": self.rel(gp), "dir": self.rel(gdir), "questions": []}
            goal["state"] = "dropped" if fm.get("dropped") else "done" if fm.get("reached") else "open"
            for qn, qp in self._numbered(f"{gdir}/*/question.md", r"/Q(\d+)-[^/]+/question\.md$", {}, "Q<n>-<name>"):
                qdir, qid = os.path.dirname(qp), f"{gid}.Q{qn}"
                qfm, qslots = self._card(qp, "question")
                q = {"title": qid, "description": "", "needs": [], "see": [], "asks": "", **qfm, "id": qid, "type": "question", "goal": gid, "slots": qslots,
                     "path": self.rel(qp), "dir": self.rel(qdir), "items": []}
                taken = {}
                steps = [s for kind in STEPS for s in self._numbered(f"{qdir}/*/{kind}.md", r"/(\d+)-[^/]+/[a-z]+\.md$", taken, "<n>-<name>")]
                for xn, xp in sorted(steps):
                    xdir, kind = os.path.dirname(xp), os.path.basename(xp)[:-3]
                    xid = f"{qid}.{xn}"
                    xfm, xslots = self._card(xp, kind)
                    x = {"title": xid, "description": "", "needs": [], "see": [], **xfm, "id": xid, "type": kind, "question": qid, "goal": gid, "slots": xslots,
                         "path": self.rel(xp), "dir": self.rel(xdir)}
                    if kind == "experiment":
                        x.setdefault("uses", [])
                        x.setdefault("override", {})
                        x["lines"] = {"confirmed": self._lines(xslots.get("Confirmed if", "")), "refuted": self._lines(xslots.get("Refuted if", ""))}
                        x["arms"] = [tuple(p.strip() for p in (i.split(": ", 1) + [""])[:2]) for i in items(xslots.get("Arms", ""))]  # (its name, what it is)
                        x["lock"] = self._lock(f"{xdir}/lock.json") if os.path.lexists(f"{xdir}/lock.json") else None
                        x["listed"] = self._ledger(xdir)
                        x["reviews"] = tsv(f"{xdir}/reviews.tsv", self.problems, self.rel(f"{xdir}/reviews.tsv"))
                        x["results"] = [{**r, "ref": f"{xid}:{r.get('name')}", "experiment": xid, "num": number(r.get("value", ""))}
                                        for r in tsv(f"{xdir}/results.tsv", self.problems, self.rel(f"{xdir}/results.tsv"))]
                    elif kind == "build":
                        x.setdefault("commits", [])
                        x.setdefault("tests", [])
                    q["items"].append(x)
                goal["questions"].append(q)
            goals.append(goal)
        for d in sorted(glob.glob(f"{self.root}/goals/*/")):  # a folder of cards with no card of its own is read by nothing
            if not os.path.lexists(f"{d}goal.md") and glob.glob(f"{d}*/question.md"):
                self.problems.append(f"tree: {self.rel(d.rstrip('/'))}: holds questions and has no goal.md; nothing under it is read")
            for q in sorted(glob.glob(f"{d}*/")) if os.path.lexists(f"{d}goal.md") else []:
                if not os.path.lexists(f"{q}question.md") and any(glob.glob(f"{q}*/{kind}.md") for kind in STEPS):
                    self.problems.append(f"tree: {self.rel(q.rstrip('/'))}: holds steps and has no question.md; nothing under it is read")
        return goals

    def _decisions(self):
        """Every decision: what there was to discuss with the operator, and once settled, what was decided and why."""
        out = []
        for n, path in self._numbered(f"{self.root}/decisions/D*.md", r"/D(\d+)-[^/]+\.md$", {}, "D<n>-<name>.md"):
            fm, slots = self._card(path, "decision")
            d = {"title": f"D{n}", "about": [], "holds": [], "parks": [], "unparks": [], "drops": [], "order": [], "folds": [], "decided": None, "date": "", "see": [], **fm, "id": f"D{n}", "type": "decision", "slots": slots,
                 "path": self.rel(path), "dir": self.rel(os.path.dirname(path))}
            d["state"] = "done" if d["decided"] else "open"
            out.append(d)
        return out

    def _struck(self):
        """The decisions struck from the record (`struck.tsv`): each was about how the lab works, never about the
        research, and its file and its log lines went with `lab strike`. The list only grows; a number in it is never
        used again."""
        rows, seen = tsv(f"{self.root}/struck.tsv", self.problems, "struck.tsv"), set()
        here = {d["id"] for d in self.decisions}
        for n, r in enumerate(rows, 2):
            ident = r["decision"]
            if not re.fullmatch(r"D[1-9]\d*", ident):
                self.problems.append(f"files: struck.tsv: row {n} names {ident!r}, which is not a decision's id")
            elif ident in here:
                self.problems.append(f"files: struck.tsv: {ident} is struck and its file is still in decisions/: `lab strike` removes both")
            elif ident in seen:
                self.problems.append(f"files: struck.tsv: {ident} is struck twice")
            seen.add(ident)
        return rows

    def _missions(self):
        """Every mission, by number: `missions/M<n>-<name>.md`, with its `status:` (next, current, done, stopped), which
        the commands write. A file written by 1.4.0 has none: it is current once its log says it was launched, else next.
        A mission is a working note, not part of the record: `lab check` checks only its form."""
        out = []
        for n, path in self._numbered(f"{self.root}/missions/*.md", r"/M(\d+)-[^/]+\.md$", {}, "M<n>-<name>.md"):
            m = {"id": f"M{n}", "n": n, "path": self.rel(path), "title": "", "carries": "", "fm": {}, "slots": {}, "description": "", "log": [], "bad": [], "last_slot": ""}
            try:
                fm, slots, description = parse(read(path, self.problems, m["path"]))
                if not isinstance(fm, dict):
                    raise ValueError("its front matter is not a set of keys")
            except Exception as err:  # reported by `lab check`; the views show what could be read
                m["bad"].append(f"cannot be read as a mission: {err}")
                m["state"] = "next"
                out.append(m)
                continue
            body = split(read(path))[1]
            m.update(fm=fm, slots=slots, description=description, title=flat(fm.get("title") or ""), carries=flat(fm.get("carries") or ""))
            m["last_slot"] = (re.findall(r"^## (.+?)\s*$", body, flags=re.M) or [""])[-1]
            for raw in slots.get("Log", "").split("\n"):
                if raw.strip():
                    hit = MISSION_LINE.match(raw.rstrip())
                    m["log"].append({"day": hit.group(1), "time": hit.group(2), "what": hit.group(3).strip()} if hit else {"bad": raw.strip()})
            status = flat(fm.get("status") or "")
            m["state"] = status if status in MISSION_STATES else ("current" if any(l.get("what") == "launched" for l in m["log"]) else "next")
            out.append(m)
        return out

    def settled_at(self, ident, decided):
        """When a decision was settled: the moment of the log line `lab decide` wrote, else the start of its day."""
        line = next((l for l in self.lines if l["about"] == ident and l["kind"] == "decision" and l["what"].startswith("Decided:")), None)
        if line:
            return line["at"]
        when = decided.get("date") if isinstance(decided, dict) else None
        return day(when) or None

    def acts(self, ident, order, since, came=(), granted=()):
        """What acted on a settled decision, earliest first: [(moment, file, text)], where `file` is the record's file
        that says so and `text` what it says there, so git can tell from which commit on it was so. A mission that
        carries it was launched (the line `lab mission launch` writes in the lab's log, which only grows), or a run or
        a trial started, after it was settled, of an experiment that its `order:` names (by its own id, its question's
        or its goal's), that sits under a goal or a question that came out of it, or that uses a resource whose amounts
        it set. `came` and `granted` add goals, questions and resources that history says came out of it. While there
        is none, the decision is a draft, and may be revised."""
        start, out = moment(since), []
        after = lambda t: moment(t) and (start is None or moment(t) >= start)
        launches = [l for l in self.lines if l["kind"] == "agent" and l["what"].startswith("Mission launched: ")]
        out += [(l["at"], "log.md", f"| {ident} | agent | {l['what']}") for l in launches if l["about"] == ident and after(l["at"])]
        said = {l["what"].split()[2] for l in launches if len(l["what"].split()) > 2}  # missions whose launch the lab's log holds, whatever they carry now
        for m in self.missions:  # a mission launched by a kit before 1.10.0 wrote no line in the lab's log: its own log says it
            if m["carries"] != ident or m["id"] in said:
                continue
            line = next((l for l in m["log"] if l.get("what") == "launched"), None)
            if line and after(f"{line['day']}T{line['time']}:00+00:00"):
                out += [(f"{line['day']}T{line['time']}:00+00:00", m["path"], f"- {line['day']} {line['time']} | launched")]
            elif not line and m["state"] != "next" and since:
                out += [(since, m["path"], f"carries: {ident}")]
        held = self.held
        scope = (set(order) | set(came) | set(held["orders"].get(ident, ()))  # what it orders, or ever ordered as committed
                 | {n["id"] for n in self.goals + self.questions if str(n.get("from")) == ident}  # and what came out of it, as now
                 | {i for i, f in held["from"].items() if f == ident})  # or as first committed
        granted = (set(granted) | {name for name, froms in held["granted"].items() if ident in froms}  # what it ever set the amounts of
                   | {name for name, r in self.resources.items() if isinstance(r, dict) and str(r.get("from")) == ident})
        for x in self.experiments:
            if scope & {x["id"], x["question"], x["goal"]} or granted & set(map(str, x.get("uses") or [])):
                out += [(r["started"], os.path.join(x["dir"], "runs.tsv"), r["id"]) for r in x["runs"] + x["trials"] if r.get("started") and after(r["started"])]
        return sorted((a for a in out if moment(a[0])), key=lambda a: moment(a[0]))

    def acted_on(self, ident, order, since):
        """The first moment anything acted on a settled decision, or None while nothing has (see `acts`)."""
        found = self.acts(ident, order, since)
        return found[0][0] if found else None

    def mission(self, ident):
        return next((m for m in self.missions if m["id"] == ident), None)

    def mission_numbers(self):
        """Every number a mission has had: those in `missions/`, closed ones included, and those whose close the lab's
        log records (a mission closed by 1.4.0 had its file removed)."""
        closed = [int(m.group(1)) for l in self.lines if l["kind"] == "agent" for m in [re.match(r"Mission (?:closed|done|stopped): M(\d+)\b", l["what"])] if m]
        return [m["n"] for m in self.missions] + closed

    def mission_steps(self, mission):
        """The steps a mission's decision orders, in its order, each with its state: what is left to carry out."""
        d = self.nodes.get(mission["carries"]) if mission else None
        if not d or d["type"] != "decision" or not d["order"]:
            return []
        place = {}
        for i, ident in enumerate(d["order"]):
            place.setdefault(ident, i)
        rank = lambda x: next((place[i] for i in (x["id"], x["question"], x["goal"]) if i in place), None)
        return sorted((x for x in self.pursued() if rank(x) is not None), key=rank)

    def _runs(self):
        out = []
        for rj in sorted(glob.glob(f"{self.store}/*/run.json") + glob.glob(f"{self.running}/*/run.json"), key=lambda p: os.path.basename(os.path.dirname(p))):
            d = os.path.dirname(rj)
            r = self._json(rj)
            ok = (isinstance(r, dict) and r.get("id") == os.path.basename(d) and isinstance(r.get("experiment"), str) and r.get("kind") in ("run", "trial")
                  and isinstance(r.get("started"), str) and moment(r["started"]) and isinstance(r.get("files", {}), dict)
                  and (r.get("ended") is None or (isinstance(r["ended"], str) and moment(r["ended"]))) and isinstance(r.get("used") or {}, dict) and isinstance(r.get("cap") or {}, dict))
            if not ok:
                self.problems.append(f"runs: {self.rel(rj)}: cannot be read as the record of the run its folder names")
                continue
            r.setdefault("files", {})
            for key in ("closed", "changed"):
                if r.get(key) is not None and not isinstance(r[key], str):
                    self.problems.append(f"runs: {self.rel(rj)}: `{key}` is a sentence")
                    r[key] = flat(str(r[key]))
            if r.get("exit") is not None and (not isinstance(r["exit"], int) or isinstance(r["exit"], bool)):
                self.problems.append(f"runs: {self.rel(rj)}: `exit` is the number the command ended with")
                r["exit"] = -1
            r["how"] = HASH if r.get("hash") == HASH else 1
            r["lost"] = ""
            r["dir"] = self.rel(d)
            r["local"] = d.startswith(self.running)
            r["missing"] = False
            r["present"] = None
            r["state"] = "running" if not r.get("ended") else "finished" if r.get("exit") == 0 else "failed"
            r["orphan"] = r["state"] == "running" and r.get("host") == os.uname().nodename and not alive(r.get("pid"))
            note = d + ".unpublished"
            r["unpublished"] = read(note).strip() if os.path.exists(note) else ""
            r["own_used"] = dict(r.get("used") or {})
            amended = d + ".amended.json"  # what the run used and did not record, stated after it ended: beside its folder, not in it
            r["amendment"] = None if r["local"] or not os.path.lexists(amended) else (self._json(amended) or {})
            a = r["amendment"]
            if isinstance(a, dict) and isinstance(a.get("used"), dict):
                fixed = a.get("corrected") if isinstance(a.get("corrected"), dict) else {}
                more = {k: v for k, v in a["used"].items() if k not in r["own_used"] or k in fixed}
                r["used"], r["used_amended"] = {**r["own_used"], **more}, sorted(k for k in more if k not in fixed)
                r["used_corrected"] = {k: r["own_used"][k] for k in more if k in fixed and k in r["own_used"]}
            out.append(r)
        here = {r["id"] for r in out}
        for x in self.experiments:  # a run the ledger lists and the store does not hold: known to have run, with nothing to read
            for e in x["listed"].values():
                if e["id"] not in here and e["started"]:
                    # what it used is runs.tsv's: the ended row's (or a `used` row's), with an amendment's on top, or a lost row's
                    used = {**(e["used"] or {}), **((e["amended"] or {}).get("used") or {})}
                    out.append({**e, "used": used, "used_known": e["used"] is not None or not e["ended"],
                                "experiment": x["id"], "dir": os.path.join("runs", e["id"]), "local": False, "missing": True, "present": [], "files": {}, "orphan": False,
                                "unpublished": "", "cap": {}, "lock": None, "plan": None, "changed": "", "host": None, "pid": None, "how": HASH,
                                "closed": f"declared lost: {e['lost']}" if e["lost"] else "", "used_by_hand": sorted(e["used"] or {}) if e["lost"] else [],
                                "state": "running" if not e["ended"] else "finished" if e["exit"] == 0 else "failed"})
        return out

    # ---------------------------------------------------------------- worked out

    def _goal_of(self, q):
        return next(g for g in self.goals if g["id"] == q["goal"])

    def present(self, r):
        """The sealed files of `r` that are in its folder now, checked only when asked for."""
        if r.get("present") is None:
            d = os.path.join(self.root, r["dir"])
            r["present"] = [p for p in r["files"] if os.path.exists(os.path.join(d, p))]
        return r["present"]

    def live(self, nodes):
        """The goals or questions still pursued: what was dropped or parked stays in the record and off the working pages."""
        return [n for n in nodes if n["state"] not in ("dropped", "parked")]

    def pursued(self):
        """The steps still pursued: under a question that is neither parked nor dropped, of a goal still active. What was
        set aside waits on a decision, not on the work, and is listed apart."""
        keep = {q["id"] for q in self.live(self.questions) if self.nodes[q["goal"]]["state"] == "open"}
        return self.in_order([x for x in self.items if x["question"] in keep])

    def ordered_by(self):
        """The settled decision that sets the order of the work, or None: the last settled decision, by number, that
        carries an `order:`. The order is agreed with the operator, so it comes only out of a decision."""
        return next((d for d in reversed(self.decisions) if d["state"] == "done" and d["order"]), None)

    def in_order(self, steps):
        """Steps in the agreed order of the work: each takes the place of its own id in the order, else of its question's,
        else of its goal's; steps that share a place, and those the order does not name, keep the order of the tree,
        the unnamed after the named."""
        d = self.ordered_by()
        if not d:
            return list(steps)
        place = {}
        for i, ident in enumerate(d["order"]):
            place.setdefault(ident, i)
        rank = lambda x: next((place[i] for i in (x["id"], x.get("question"), x.get("goal")) if i in place), len(d["order"]))
        return sorted(steps, key=rank)  # a stable sort: what shares a place keeps the order of the tree

    def set_aside(self):
        """What was set aside, for the page and the view that list it: parked and dropped questions, and goals that
        were reached or dropped."""
        return {"parked": [q for q in self.questions if q["state"] == "parked"],
                "dropped": [q for q in self.questions if q["state"] == "dropped"],
                "goals": [g for g in self.goals if g["state"] != "open"]}

    def question_of(self, ident):
        m = re.match(r"(G\d+\.Q\d+)", ident)
        return self.nodes.get(m.group(1)) if m else None

    def open_decisions(self):
        return [d for d in self.decisions if d["state"] == "open"]

    def holding(self, ident):
        """The open decisions that hold this node: a decision holds what it lists, and everything under it."""
        return [d for d in self.open_decisions() if any(ident == h or ident.startswith(h + ".") for h in d["holds"])]

    def settled(self, node):
        """Whether the decision a goal or a question came from has been settled."""
        return self.nodes.get(str(node.get("from")), {}).get("state") == "done"

    def settled_for(self, ident):
        """A settled decision that is about exactly this node: what a cap above the lab's amounts rests on."""
        return next((d for d in self.decisions if d["state"] == "done" and ident in d["about"]), None)

    def held_by(self, decision):
        """The experiments and builds an open decision holds, still to be done."""
        if decision["state"] != "open":
            return []
        return [x for x in self.items if x["state"] not in CLOSED and any(x["id"] == h or x["id"].startswith(h + ".") for h in decision["holds"])]

    def metered(self, name):
        r = self.resources.get(name) or {}
        return amount(r.get("granted"))

    def granted_by(self, name):
        """The settled decision that set a metered resource's amounts, or None."""
        d = self.nodes.get(str((self.resources.get(name) or {}).get("from")))
        return d if d and d["type"] == "decision" and d["state"] == "done" and name in d["about"] else None

    def cap(self, x, name):
        """What one run of this experiment may use of a resource: its override, or the lab's amount for one run."""
        return x["override"].get(name, (self.resources.get(name) or {}).get("per_run"))

    def other_use(self, name):
        """Use of a resource outside any run, such as a machine woken when nothing ran: [{date, amount, what}]."""
        rows = (self.resources.get(name) or {}).get("other_use") or []
        return [r for r in rows if isinstance(r, dict) and amount(r.get("amount"))] if isinstance(rows, list) else []

    def used(self, name):
        return sum(v for v in ((r.get("used") or {}).get(name, 0) for r in self.runs) if amount(v)) + sum(r["amount"] for r in self.other_use(name))

    def committed(self, name):
        """What the runs still going may yet use."""
        return sum(v for v in ((r.get("cap") or {}).get(name) or 0 for r in self.runs if r["state"] == "running") if amount(v))

    def left(self, name):
        return (self.resources.get(name) or {}).get("granted", 0) - self.used(name) - self.committed(name)

    def before_hash(self, x):
        return text_hash("\n".join(f"{k}\n{flat(x['slots'].get(k, ''))}" for k in BEFORE))

    def plan_hash(self, x, how=HASH, cache=False):
        d = os.path.join(self.root, x["dir"], "plan")
        return tree_hash(d, how, cache) if os.path.isdir(d) else "-"

    def plan_is(self, x, pinned, how=HASH):
        """Whether a hash of plan/ that a lock or a run holds is plan/ as it is now. lab-kit 1.0.0 hashed what Python
        leaves in a folder, and no later kit does: under a lock that 1.0.0 made, a hash that does not match is tried
        once more the way 1.0.0 hashed, before a change is reported."""
        if pinned == self.plan_hash(x, how):
            return True
        return (x.get("lock") or {}).get("kit") == "1.0.0" and pinned == self.plan_hash(x, how, cache=True)

    def plans_differ(self, x, a, b, how=HASH):
        """Whether two hashes of plan/, held by a lock and a run or by two runs, are of two different plans. Under a
        lock that 1.0.0 made, one may count what Python left and the other not: both are then plan/ as it is now."""
        return a != b and not (self.plan_is(x, a, how) and self.plan_is(x, b, how))

    def content(self, x, stage, how=HASH):
        """One hash of what a review of this stage reads: the lines and the plan, or the results and the run they come
        from. The results are hashed as text, so the same rows with other line ends are the same rows."""
        if stage == "plan":
            return text_hash(self.before_hash(x) + self.plan_hash(x, how))[:16]
        rows = os.path.join(self.root, x["dir"], "results.tsv")
        return text_hash((text_hash(read(rows)) if os.path.isfile(rows) else "-") + str((x.get("finished") or {}).get("seal")))[:16]

    def reviewed(self, x, stage):
        """The last review of this stage, and whether what it read is still what is there. A failed results review is final."""
        rows = [r for r in x["reviews"] if r.get("stage") == stage]
        if stage == "results" and any(r.get("verdict") == "fail" for r in rows):
            return "fail", True
        if not rows:
            return None, False
        return rows[-1].get("verdict"), rows[-1].get("of") in (self.content(x, stage), self.content(x, stage, 1))  # a review made before folders were hashed as now still stands

    def terms(self, slots):
        """What a card demands in machine terms: each bar's role (answer, readable, counts, or none), result name,
        comparison and number, on its side, and each arm's name. The words around them are not in it: they may be made
        clearer after the lock."""
        sides = {}
        for side, slot in (("confirmed", "Confirmed if"), ("refuted", "Refuted if")):
            sides[side] = sorted([l["role"] or "", l["name"], l["op"], repr(l["num"])] if l["test"] else [l["role"] or "", "no test"] for l in self._lines(slots.get(slot, "")))
        arms = sorted(tuple(p.strip() for p in (i.split(": ", 1) + [""])[:2])[0] for i in items(slots.get("Arms", "")))
        return {**sides, "arms": arms}

    def terms_hash(self, x):
        return text_hash(json.dumps(self.terms(x["slots"]), sort_keys=True))

    def locked_terms(self, x):
        """The hash of what the experiment demanded in machine terms when it was locked, and where it was read from. A
        lock made since 1.3.0 holds it (`terms`). An earlier lock holds only the hash of the whole plan as it was locked
        (`card`): its terms are read from the card as git holds it in the version whose plan has that hash. None when
        neither is there, and the whole plan is then held as it was locked."""
        lock = x["lock"] or {}
        if isinstance(lock.get("terms"), str):
            return lock["terms"], "lock"
        if lock.get("card") == self.before_hash(x):
            return self.terms_hash(x), "card"
        cache = self.__dict__.setdefault("_locked_terms", {})
        if x["id"] not in cache:
            cache[x["id"]] = None
            import subprocess
            git = lambda *a: subprocess.run(["git", "-C", self.root, *a], capture_output=True, text=True, errors="replace")
            log = git("log", "--follow", "--format=commit %H", "--name-only", "--", x["path"])
            commit = None
            for line in log.stdout.splitlines() if log.returncode == 0 else []:
                if line.startswith("commit "):
                    commit = line[7:].strip()
                elif line.strip() and commit:
                    shown = git("show", f"{commit}:{line.strip()}")
                    if shown.returncode != 0:
                        continue
                    try:
                        _, slots, _ = parse(shown.stdout.replace("\r\n", "\n"))
                    except Exception:
                        continue
                    if text_hash("\n".join(f"{k}\n{flat(slots.get(k, ''))}" for k in BEFORE)) == lock.get("card"):
                        cache[x["id"]] = text_hash(json.dumps(self.terms(slots), sort_keys=True))
                        break
        return (cache[x["id"]], "git") if cache[x["id"]] else (None, None)

    def lock_holds(self, x):
        """The lock holds what the experiment demands in machine terms: the result, the comparison and the number of
        each bar, the name of each arm, and the resources it uses. The words of the plan may be made clearer after the
        lock; what they demand may not. The apparatus in plan/ is pinned by each run, and may change between runs while
        none has finished."""
        lock = x["lock"]
        if not lock or not (lock.get("uses") is None or sorted(lock["uses"]) == sorted(x["uses"])):
            return False
        held, _ = self.locked_terms(x)
        return self.terms_hash(x) == held if held else lock.get("card") == self.before_hash(x)

    def ticks(self, x):
        """Each line with whether it holds: True, False, or None while its result is not there."""
        own = {r["name"]: r for r in x["results"]}
        out = {}
        for side in ("confirmed", "refuted"):
            out[side] = []
            for l in x["lines"][side]:
                row = own.get(l.get("name"))
                ok = OPS[l["op"]](row["num"], l["num"]) if l["test"] and row and row["num"] is not None else None
                out[side].append({**l, "holds": ok, "row": row})
        for l in out["confirmed"]:  # a bar a refuted-if line already states from the other side: read once, there
            l["twice"] = any(complement(l, r) for r in out["refuted"])
        return out

    def outcome(self, x):
        """Confirmed when every confirmed-if line holds, refuted when any refuted-if line holds, unclear in between. None while a tested result is missing."""
        t = self.ticks(x)
        every = t["confirmed"] + t["refuted"]
        if not every or any(l["holds"] is None for l in every):
            return None
        if any(l["holds"] for l in t["refuted"]):
            return "refuted"
        return "confirmed" if t["confirmed"] and all(l["holds"] for l in t["confirmed"]) else "unclear"

    def replaced_by(self, ident):
        return next((x for x in self.experiments if x.get("replaces") == ident and not x.get("dropped")), None)

    def parked_by(self, ident):
        """The settled decision that parked this question, or None. The last settled decision, by number, that parks or
        unparks it has the say: a question is set aside, and brought back, only by a decision."""
        last = None
        for d in self.decisions:
            if d["state"] == "done" and (ident in d["parks"] or ident in d["unparks"]):
                last = d
        return last if last and ident in last["parks"] else None

    def _question_state(self, q):
        if q.get("dropped") or self._goal_of(q).get("dropped"):
            return "dropped"
        if q.get("answer") in ANSWERS:
            q["label"] = q["answer"]
            return "done"
        if self.parked_by(q["id"]):
            return "parked"
        return "open" if self.settled(q) else "waiting"

    def _reach(self):
        """For each step, every step it needs, directly or through what it needs: {id: {ids}}. A step that is in its
        own set needs itself, which `lab check` reports."""
        needs = {x["id"]: [i for i in x["needs"] if self.nodes.get(i, {}).get("type") in STEPS] for x in self.items}
        out = {}
        for ident in needs:
            seen, todo = set(), list(needs[ident])
            while todo:
                i = todo.pop()
                if i not in seen:
                    seen.add(i)
                    todo += needs[i]
            out[ident] = seen
        return out

    def _in_order(self):
        """The steps in the order their states are worked out: each after every step it needs, earlier or later in the
        tree, and otherwise in tree order. Steps that need each other in a circle have no such order: the walk does not
        go round, and `_blocked` holds each of them whatever the others' states."""
        by, out, met = {x["id"]: x for x in self.items}, [], set()
        for first in self.items:
            if first["id"] in met:
                continue
            met.add(first["id"])
            path = [(first, iter(first["needs"]))]
            while path:
                x, needs = path[-1]
                need = next((by[i] for i in needs if i in by and i not in met), None)
                if need is None:
                    out.append(path.pop()[0])
                else:
                    met.add(need["id"])
                    path.append((need, iter(need["needs"])))
        return out

    def _blocked(self, x):
        """Why nothing under this item may move yet, or None."""
        q, g = self.nodes[x["question"]], self.nodes[x["goal"]]
        if g["state"] != "open":
            return f"{g['id']} is {'reached' if g['state'] == 'done' else g['state']}"
        if q["state"] == "waiting":
            return f"the decision {q.get('from') or 'it comes from'} to be settled"
        if q["state"] == "parked":
            return f"{q['id']} is parked by {self.parked_by(q['id'])['id']}: a decision that unparks it comes first"
        if q["state"] != "open":
            return f"{q['id']} is {('answered ' + q['label']) if q['state'] == 'done' and q['label'] != 'found' else 'answered with what was found' if q['state'] == 'done' else q['state']}"
        for need in x.get("needs") or []:
            n = self.nodes.get(need)
            if n and x["id"] in self.reach.get(need, {need} if need == x["id"] else ()):  # a circle of needs: nothing in it moves
                return f"{need} {n['title']}, which needs {x['id']} in turn: no step in a circle of needs can move" if need != x["id"] else f"{need}, which is itself: a step cannot need itself"
            if not n or n["type"] not in STEPS:  # held here as `lab check` reports it: a need names a step
                return f"{need}, which {'is not an experiment, a build or a reading' if n else 'does not exist'}: correct the need or remove it"
            if n.get("state") in ("dropped", "replaced"):
                if n.get("finished"):  # a run of it finished before it was set aside: what it made is there to use
                    continue
                return f"{need} {n['title']}, which is {n['state']}: remove the need or replace it"  # it will never be done
            if n.get("state") != "done":
                return f"{need} {n['title']}"
        return None

    def _reading_state(self, r):
        """A reading is done once it says what was seen and what that suggests. Nothing locks it and nothing reviews it:
        it looks at what already exists, with no bar set in advance, so it can suggest and never confirm."""
        if r.get("dropped"):
            return "dropped", "", False
        if all(flat(r["slots"].get(k, "")) for k in ("Seen", "Suggests")):
            return "done", "", False
        why = self._held(r)
        if why:
            return "waiting", why, False
        if not flat(r["slots"].get("Looks at", "")):
            return "open", "say what it looks at, and where that is", True
        started = any(l["about"] == r["id"] for l in self.lines)
        return ("running" if started else "open"), "read it; then write what was seen and what it suggests", True

    def _build_state(self, b):
        if b.get("dropped"):
            return "dropped", "", False
        if b["commits"]:
            return "done", "", False
        why = self._held(b)
        if why:
            return "waiting", why, False
        started = any(l["about"] == b["id"] for l in self.lines)
        return ("running" if started else "open"), "build it; then put its commits and its tests on the card", True

    def _held(self, x):
        """What a step that has not run waits on, or None: an open decision that holds it, something outside the lab
        (`waiting_on:`), or what `_blocked` names."""
        held = self.holding(x["id"])
        if held:
            return f"the decision {held[0]['id']} to be settled"
        if x.get("waiting_on"):
            return str(x["waiting_on"])
        return self._blocked(x)

    def _experiment_state(self, x):
        """An experiment's state, what is next for it, and whether that is the agent's to do."""
        verdict, fresh = self.reviewed(x, "results")
        x["reviewed"] = bool(x["finished"] and x["results"] and verdict == "pass" and fresh)
        x["outcome"] = self.outcome(x) if x["reviewed"] else None
        if x.get("dropped"):
            return "dropped", "", False
        if self.replaced_by(x["id"]):
            return "replaced", "", False
        if verdict == "fail":  # its run finished and its results may not be named: done, and void
            x["outcome"] = "void"
            return "done", "", False
        if x["reviewed"] and x["outcome"] and all(flat(x["slots"].get(k, "")) for k in ("Found", "Means")):
            return "done", "", False
        going = [r for r in x["runs"] + x["trials"] if r["state"] == "running"]
        if any(not r["orphan"] for r in going):
            return "running", "the run to end", False
        if going:
            return "open", "close its run, whose process is gone (`lab runs` names it)", True
        if not x["finished"]:  # an open decision or a missing need holds what has not run; what has run is read and reviewed regardless
            why = self._held(x)
            if why:
                return "waiting", why, False
        if not x["lock"]:
            lines = x["lines"]["confirmed"] + x["lines"]["refuted"]
            if not flat(x["slots"].get("Compares", "")) or not x["arms"] or not flat(x["slots"].get("Cases", "")) or not x["lines"]["confirmed"] or not x["lines"]["refuted"] or any(not l["test"] for l in lines):
                return "open", "write what it compares, each arm, the cases, and its lines, each with the result it tests", True
            if not os.path.isdir(os.path.join(self.root, x["dir"], "plan")) or not os.listdir(os.path.join(self.root, x["dir"], "plan")):
                return "open", "put the configuration and the code the run executes in plan/", True
            if any(self.metered(r) for r in x["uses"]) and self.reviewed(x, "plan") != ("pass", True):
                return "open", "send the plan to a reviewer: its run uses a metered resource", True
            return "open", "lock it", True
        if not x["finished"]:
            if x["runs"]:
                return "open", "read why its last run failed; run it again under the same lock, or replace the experiment", True
            return "open", "run it", True
        if not x["results"]:
            return "open", "write a result row for each number its lines test", True
        missing = sorted({l["name"] for l in x["lines"]["confirmed"] + x["lines"]["refuted"] if l["test"]} - {r["name"] for r in x["results"]})
        if missing:
            return "open", f"add the results its lines test: {', '.join(missing)}", True
        if not x["reviewed"]:
            return "open", "send the results to a reviewer", True
        return "open", "write Found and Means, naming its results", True

    def doing(self):
        """What the record says the agent is on: its last `doing` line, until a later line about the same card ends it."""
        last = None
        for l in self.lines:
            if l["kind"] == "doing":
                last = l
            elif last and l["kind"] in CLOSES and l["about"] == last["about"]:
                last = None
        if last and self.nodes.get(last["about"], {}).get("state") in CLOSED:
            return None
        return last

    def last_record(self):
        """When the record last changed, as far as it says itself: the latest log line, lock, run start or run end."""
        seen = [l["at"] for l in self.lines if l["time"]] + [x["lock"]["locked"] for x in self.experiments if x["lock"] and x["lock"].get("locked")]
        seen += [r[k] for r in self.runs for k in ("started", "ended") if r.get(k)]
        times = [t for t in (moment(s) for s in seen) if t]
        return max(times) if times else None

    def chain(self, x):
        """The experiments this one replaced, the latest first."""
        out, old = [], x.get("replaces")
        while old in self.nodes and old not in [o["id"] for o in out]:
            out.append(self.nodes[old])
            old = self.nodes[old].get("replaces")
        return out

    def spent(self, x, name):
        """What every run and trial run of an experiment has used of a resource."""
        return sum(v for v in ((r.get("used") or {}).get(name, 0) for r in x["runs"] + x["trials"]) if amount(v))

    def yours(self):
        """Everything the agent can move now, with what is next on each: the steps, then the questions and goals that
        have nothing left under them to move."""
        return self.in_order([x for x in self.items if x["mine"]] + self.to_settle())

    def to_settle(self):
        """The open questions with no step open, waiting or running under them, and the open goals whose every question
        is settled or that have none yet, each with what is next on it. Only someone reading the question can tell whether what finished
        answers it, so nothing here is worked out into an answer: it is listed so that it is never left in silence.
        What an open decision holds waits on the decision and is not listed. The text goes on the node as its `next`,
        as a step's does; a Lab is read afresh for every command."""
        out = []
        for g in self.goals:
            if g["state"] != "open" or self.holding(g["id"]):
                continue
            for q in g["questions"]:
                if q["state"] != "open" or self.holding(q["id"]) or any(x["state"] not in CLOSED for x in q["items"]):
                    continue
                usable = [x["id"] for x in q["items"] if x["type"] == "experiment" and x["state"] == "done" and x.get("outcome") != "void"]
                if usable:
                    q["next"] = (f"every step under it is closed and {', '.join(usable)} finished: answer it (lab answer {q['id']} ...), "
                                 "add the next experiment, or bring parking it to the operator in a decision")
                elif q["items"]:
                    q["next"] = ("no step is left under it and no experiment finished that is not void: add an experiment, "
                                 "or bring parking or dropping it to the operator in a decision")
                else:
                    q["next"] = f"nothing under it yet: plan its first experiment (lab new experiment {q['id']} \"<title>\")"
                out.append(q)
            if not g["questions"]:
                g["next"] = "no question under it yet: bring its first question to the operator in a decision"
                out.append(g)
            elif all(q["state"] in ("done", "parked", "dropped") for q in g["questions"]):
                g["next"] = "every question under it is answered, parked or dropped: bring closing it (reached or dropped) to the operator in a decision"
                out.append(g)
        return out

    def since(self, day=None):
        """What happened since the last decision was recorded, or since a day."""
        last = max((i for i, l in enumerate(self.lines) if l["kind"] == "decision"), default=-1)
        if day:
            return [l for l in self.lines if l["day"] >= day and l["kind"] in CLOSES], day
        return [l for l in self.lines[last + 1:] if l["kind"] in CLOSES], (self.lines[last]["day"] if last >= 0 else None)

    def named(self, text, home=None):
        """Every result a card's text names: (the text as written, the result row or None)."""
        out = []
        for m in NAMED.finditer(text or ""):
            owner = m.group(1) or home
            out.append((m.group(0), self.results.get(f"{owner}:{m.group(2)}") if owner else None))
        return out

    def fill(self, text, home=None, show=None):
        """A card's text with each named result's value in place. A name that is not a result stays as written."""
        show = show or shown

        def one(m):
            owner = m.group(1) or home
            row = self.results.get(f"{owner}:{m.group(2)}") if owner else None
            return show(row) if row else m.group(0)
        return NAMED.sub(one, text or "")

    def at(self, path):
        """The node a file or a folder of the lab belongs to: a card, anything under an experiment, a run."""
        path = os.path.normpath(path)
        path = self.rel(path) if os.path.isabs(path) else path
        for n in self.nodes.values():
            if n["path"] == path:
                return n
        for r in self.runs:
            if (path + "/").startswith(r["dir"] + "/"):
                return self.nodes.get(r.get("experiment"))
        under = [n for n in self.nodes.values() if n["type"] != "decision" and (path + "/").startswith(n["dir"] + "/")]
        return max(under, key=lambda n: len(n["dir"]), default=None)

    def store_host(self):
        return os.environ.get("LAB_STORE_HOST") or self.cfg.get("store_host")
