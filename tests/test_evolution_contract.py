"""Govern every skill evolution ledger in the marketplace.

Hexaemeron-local rules stay in plugins/hexaemeron/tests/test_evolution.py.
This file owns the rules that hold for every governed skill, wherever it
lives, and deliberately assumes nothing about baseline version numbers:
skills adopt this contract at whatever version they already declared.
"""

from pathlib import Path
import hashlib
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
PLUGINS = ROOT / "plugins"
SPECIMENS = ROOT / "tests" / "fixtures" / "evolution-contract"
KRONOS_LEDGER = PLUGINS / "hexaemeron" / "skills" / "kronos" / "EVOLUTION.md"

# Vendored or third-party skills are not governed and keep no ledger. The
# bundled Pashov suite stays covered by Hexaemeron's own plugin frontier.
UNGOVERNED = {"fizz", "fizz-convert", "fizz-sync", "x-ray", "solidity-auditor"}

AXES = ("baseline", "evolution", "generation", "epoch")
FIAT_FRONTIER = (
    "every delegated next envelope carries a deterministic fiat-task-identity/v1 "
    "handle naming the run's task, phase and role, and next --task-handle refuses "
    "a stale, malformed or delegate-less handle before any packet is emitted; "
    "closed audit history still ships in the tree as frozen prose, and an audit "
    "round has no field for its evidence, which lands in Leads not pursued."
)
FIAT_NEXT_JOB = (
    "Complete "
    "[skills#1212](https://github.com/wildcat-finance/skills/issues/1212): move "
    "closed audit history off the tree, keep every moved file by SHA-256 with a "
    "per-run index, split an Evidence field out of Leads not pursued, and make a "
    "study name what it read. Accepted when audit/ on main holds MANIFEST.json, "
    "the index/ directory and the open runs' logs only, every manifest entry "
    "verifies at its locator commit and the three retargeted tests pass, "
    "audit_synopsis.py --check . exits 0 and renders every index file "
    "deterministically, one Fiat run completes with Warden records carrying "
    "Evidence: that its receipts bind and its index omits, and a study written "
    "after the change cites the index files it opened whole, each search with its "
    "pattern, and the sources it fetched by digest."
)
PROTASIS_FRONTIER = (
    "Protasis checks the fixed mechanical shape of study items, risk registers, "
    "study amendments, runbook steps, runbook amendments, and optional version "
    "relations through one bounded scanner."
)
PROTASIS_NEXT_JOB = "None -- mature"
ELENCHUS_FRONTIER = (
    "A check overlays a fix's changed tests onto the parent and classifies "
    "unittest, Forge and Node guards from fresh runner-owned reports, while "
    "diagnostics remain inert evidence."
)

# VERSIONING.md's optional declared-inputs block. The definition lives there;
# these constants are that definition made executable over every ledger.
DECLARED_INPUTS_INFO = "declared-inputs"
DECLARED_INPUTS_MAX_ROWS = 16
DECLARED_INPUTS_MAX_BLOCK_BYTES = 4096
DECLARED_INPUTS_MAX_ID_BYTES = 64
DECLARED_INPUTS_MAX_NOTE_BYTES = 200
DECLARED_INPUTS_KINDS = frozenset(
    {"credential", "endpoint", "person", "corpus", "tool"}
)
DECLARED_INPUTS_AVAILABILITY = frozenset({"available", "absent", "unknown"})
DECLARED_INPUTS_ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
# hexctl.py's own fence rule, copied rather than imported because this suite
# governs ledgers in plugins that do not ship the controller. A check that
# disagreed with the reader it protects would refuse the wrong files.
FENCE = re.compile(r"^ {0,3}(?P<mark>`{3,}|~{3,})(?P<info>.*)$")
HEADER_BULLET = re.compile(r"^- [^:]+: .+$")
# The four fields the canonical frontier line digests, in that order.
FRONTIER_FIELDS = (
    "Frontier status",
    "Frontier revision",
    "Current frontier",
    "Next Fiat job",
)


def field(text, name):
    match = re.search(rf"(?m)^- {re.escape(name)}: (.+)$", text)
    if match is None:
        raise AssertionError(f"missing {name}")
    return match.group(1).strip().strip("`")


def version_parts(label, skill):
    match = re.fullmatch(rf"{re.escape(skill)}-v(\d+)\.(\d+)\.(\d+)", label)
    if match is None:
        raise AssertionError(f"invalid version label for {skill}: {label}")
    return tuple(int(part) for part in match.groups())


def history_rows(text):
    table = re.compile(
        r"^\| `(?P<version>[^`]+)` \| (?P<axis>baseline|evolution|generation|epoch) "
        r"\| `(?P<revision>[^`]+)` \| `(?P<digest>[0-9a-f]{64})` "
        r"\| (?P<evidence>.*?) \| (?P<change>.*?) \|$"
    )
    compact = re.compile(
        r"^- `(?P<version>[^`]+)` \| (?P<axis>baseline|evolution|generation|epoch) "
        r"\| `(?P<revision>[^`]+)` \| `(?P<digest>[0-9a-f]{64})` "
        r"\| (?P<evidence>.*?) \| (?P<change>.*?)$"
    )
    rows = []
    for line in text.splitlines():
        match = table.fullmatch(line) or compact.fullmatch(line)
        if match is not None:
            rows.append(match.groupdict())
    return rows


def governed_skills():
    """Every skill directory holding a SKILL.md, minus the ungoverned ones."""
    for skill_md in sorted(PLUGINS.glob("*/skills/**/SKILL.md")):
        directory = skill_md.parent
        if directory.name in UNGOVERNED:
            continue
        yield directory.name, directory


def fenced_blocks(text):
    """Every fenced region, with its own line numbers and closing state."""
    blocks, current = [], None
    for index, line in enumerate(text.splitlines()):
        fence = FENCE.match(line)
        if fence is None:
            if current is not None:
                current["rows"].append(line)
                current["raw"].append(line)
            continue
        sequence, info = fence.group("mark"), fence.group("info").strip()
        if current is None:
            current = {
                "start": index,
                "mark": sequence[0],
                "length": len(sequence),
                "info": info,
                "rows": [],
                "raw": [line],
                "closed": False,
            }
        elif (
            sequence[0] == current["mark"]
            and len(sequence) >= current["length"]
            and not info
        ):
            current["closed"] = True
            current["raw"].append(line)
            blocks.append(current)
            current = None
        else:
            current["rows"].append(line)
            current["raw"].append(line)
    if current is not None:
        blocks.append(current)
    return blocks


def unfenced_lines(text):
    """Lines outside fenced code, numbered as they are in the whole file."""
    visible, mark, length = [], None, None
    for index, line in enumerate(text.splitlines()):
        fence = FENCE.match(line)
        if fence is not None:
            sequence, info = fence.group("mark"), fence.group("info").strip()
            if mark is None:
                mark, length = sequence[0], len(sequence)
            elif sequence[0] == mark and len(sequence) >= length and not info:
                mark, length = None, None
            continue
        if mark is None:
            visible.append((index, line))
    return visible


def unfenced_field(text, name):
    """Read one header field the way hexctl's _ledger_field_bytes reads it."""
    prefix = f"- {name}: "
    values = [
        line[len(prefix):]
        for _, line in unfenced_lines(text)
        if line.startswith(prefix)
    ]
    if len(values) != 1:
        raise AssertionError(f"missing or ambiguous {name}")
    return values[0].strip().strip("`")


def declared_inputs_defects(text):
    """Every way one ledger breaks the declared-inputs contract.

    Codes come back as a list rather than as a raised refusal so a single
    specimen can show every rule it breaks at once. A ledger carrying no
    block, which is all 27 of them today, returns nothing.
    """
    defects = []
    blocks = fenced_blocks(text)
    visible = unfenced_lines(text)
    for block in blocks:
        if not block["closed"]:
            defects.append(
                "V001 a fenced block is never closed, so every line below it "
                "is hidden from a reader that skips fenced code"
            )
    declared = [block for block in blocks if block["info"] == DECLARED_INPUTS_INFO]
    if len(declared) > 1:
        defects.append(
            f"V002 {len(declared)} declared-inputs blocks, where at most one "
            "is allowed"
        )
    history = [index for index, line in visible if line == "## History"]
    limit = history[0] if history else len(text.splitlines())
    bullets = [
        index
        for index, line in visible
        if index < limit and HEADER_BULLET.fullmatch(line)
    ]
    for block in declared:
        if bullets and block["start"] < bullets[-1]:
            defects.append(
                "V003 the declared-inputs block opens above the last frontier "
                "header bullet"
            )
        if history and block["start"] > history[0]:
            defects.append(
                "V004 the declared-inputs block opens below the History heading"
            )
        if block["closed"]:
            defects.extend(declared_inputs_row_defects(block))
    return defects


def declared_inputs_row_defects(block):
    """The row, field and byte rules, applied to one closed block."""
    defects = []
    rows = [line for line in block["rows"] if line.strip()]
    if len(rows) > DECLARED_INPUTS_MAX_ROWS:
        defects.append(
            f"V014 the declared-inputs block carries {len(rows)} rows, past "
            f"{DECLARED_INPUTS_MAX_ROWS}"
        )
    measured = len(("\n".join(block["raw"]) + "\n").encode("utf-8"))
    if measured > DECLARED_INPUTS_MAX_BLOCK_BYTES:
        defects.append(
            f"V015 the declared-inputs block is {measured} bytes, past "
            f"{DECLARED_INPUTS_MAX_BLOCK_BYTES}"
        )
    seen = set()
    for line in rows:
        if line.lstrip()[:1] in {"-", "|", "`"}:
            defects.append(
                "V005 a declared-inputs row opens with a hyphen, a pipe or a "
                "backtick, which another reader would take for ledger prose"
            )
            continue
        fields = [part.strip() for part in line.split("|")]
        if len(fields) != 4:
            defects.append(
                f"V006 a declared-inputs row carries {len(fields)} fields "
                "rather than four"
            )
            continue
        if not all(fields):
            defects.append("V007 a declared-inputs row carries an empty field")
            continue
        identifier, kind, availability, note = fields
        if DECLARED_INPUTS_ID.fullmatch(identifier) is None:
            defects.append(
                f"V008 declared-inputs id {identifier!r} is not kebab-case"
            )
        identifier_bytes = len(identifier.encode("utf-8"))
        if identifier_bytes > DECLARED_INPUTS_MAX_ID_BYTES:
            defects.append(
                f"V012 a declared-inputs id is {identifier_bytes} bytes, past "
                f"{DECLARED_INPUTS_MAX_ID_BYTES}"
            )
        if identifier in seen:
            defects.append(
                f"V009 declared-inputs id {identifier!r} is declared twice"
            )
        seen.add(identifier)
        if kind not in DECLARED_INPUTS_KINDS:
            defects.append(
                f"V010 declared-inputs kind {kind!r} is outside the closed set"
            )
        if availability not in DECLARED_INPUTS_AVAILABILITY:
            defects.append(
                f"V011 declared-inputs availability {availability!r} is outside "
                "the closed set"
            )
        note_bytes = len(note.encode("utf-8"))
        if note_bytes > DECLARED_INPUTS_MAX_NOTE_BYTES:
            defects.append(
                f"V013 a declared-inputs note is {note_bytes} bytes, past "
                f"{DECLARED_INPUTS_MAX_NOTE_BYTES}"
            )
    return defects


def kronos_ledger():
    """The live ledger every specimen below is built from."""
    return KRONOS_LEDGER.read_text(encoding="utf-8")


def specimen(name, placement):
    """The live Kronos ledger carrying one fixture block at one placement.

    Each specimen is built from a ledger the readers actually parse, so a
    refusal stays bound to real bytes rather than to a hand-written stand-in
    that can drift from the shape this contract governs.
    """
    lines = kronos_ledger().splitlines()
    block = (SPECIMENS / name).read_text(encoding="utf-8").rstrip("\n").splitlines()
    history = lines.index("## History")
    bullets = [
        index for index in range(history) if HEADER_BULLET.fullmatch(lines[index])
    ]
    anchors = {
        "above-header-bullets": bullets[0],
        "after-header-bullets": bullets[-1] + 1,
        "after-history": history + 1,
    }
    anchor = anchors[placement]
    return "\n".join(lines[:anchor] + ["", *block, ""] + lines[anchor:]) + "\n"


class EvolutionContractTests(unittest.TestCase):
    def test_sapheneia_generation_keeps_the_held_frontier(self):
        ledger = (
            PLUGINS / "sapheneia" / "skills" / "sapheneia" / "EVOLUTION.md"
        ).read_text(encoding="utf-8")
        self.assertEqual(field(ledger, "Current version"), "sapheneia-v0.3.0")
        self.assertEqual(field(ledger, "Frontier status"), "open")
        self.assertEqual(field(ledger, "Frontier revision"), "cross-model-corpus")
        self.assertEqual(
            field(ledger, "Current frontier"),
            "Cross-model behaviour has not yet been held against a published AuDHD task corpus.",
        )
        self.assertEqual(
            field(ledger, "Next Fiat job"),
            "Build and publish a held cross-model corpus covering debugging, explanation, destructive-action and long-running task turns, then reconcile the ten rules against its results. Before the run finishes, cold-read and reconcile all mutable first-party marketplace prose.",
        )
        rows = history_rows(ledger)
        latest = rows[-1]
        self.assertEqual(latest["version"], "sapheneia-v0.3.0")
        self.assertEqual(latest["axis"], "generation")
        self.assertEqual(latest["revision"], "cross-model-corpus")
        self.assertEqual(
            latest["digest"],
            "06034ab3a9291b328ab65bef2436652833ac137dcb5726dee911a08fa632df87",
        )
        self.assertIn("ADR-074", latest["evidence"])
        self.assertIn("every piece of prose the agent writes", latest["change"])
        self.assertIn("Next Fiat job stay unchanged", latest["change"])

    def test_brevitas_fiat_audit_record_mode_keeps_held_frontier(self):
        ledger = (
            PLUGINS / "brevitas" / "skills" / "brevitas" / "EVOLUTION.md"
        ).read_text(encoding="utf-8")
        self.assertEqual(field(ledger, "Current version"), "brevitas-v0.4.0")
        self.assertEqual(field(ledger, "Frontier status"), "open")
        self.assertEqual(field(ledger, "Frontier revision"), "held-engineering-corpus")
        self.assertEqual(
            field(ledger, "Current frontier"),
            "The linter has not been forward-tested across a held cross-model corpus of engineering reviews, and preservation of counterexamples and reproduction steps remains agent-checked.",
        )
        self.assertEqual(
            field(ledger, "Next Fiat job"),
            "Forward-test Brevitas across held x-ray, Solidity-auditor, gas, invariant and diff-review outputs, then add every confirmed structural bypass to the corpus without weakening evidence precedence. Before the run finishes, cold-read and reconcile all mutable first-party marketplace prose. Change a skill's Next Fiat job only when that exact frontier job completed; otherwise leave it unchanged.",
        )
        latest = history_rows(ledger)[-1]
        self.assertEqual(latest["version"], "brevitas-v0.4.0")
        self.assertEqual(latest["axis"], "generation")
        self.assertEqual(latest["revision"], "held-engineering-corpus")
        self.assertEqual(
            latest["digest"],
            "dcff4f6b1397570468dedb18a1ebaa5f45377272bcd2f71cd69ad6818eeb0b62",
        )
        self.assertIn("skills#453", latest["evidence"])
        self.assertIn("fiat-audit-record", latest["change"])
        self.assertIn("Next Fiat job remain byte-identical", latest["change"])

    def test_fiat_link_gate_generation_holds_the_audit_history_successor(self):
        ledger = (
            PLUGINS / "hexaemeron" / "skills" / "fiat" / "EVOLUTION.md"
        ).read_text(encoding="utf-8")
        self.assertEqual(field(ledger, "Frontier status"), "open")
        self.assertEqual(field(ledger, "Frontier revision"), "delegated-task-identity")
        self.assertEqual(field(ledger, "Current frontier"), FIAT_FRONTIER)
        self.assertEqual(field(ledger, "Next Fiat job"), FIAT_NEXT_JOB)
        # The link-gate generation was the newest row until the archive
        # generation; it moves neither the revision nor the held job.
        latest = next(row for row in history_rows(ledger) if row["version"] == "fiat-v6.59.1")
        self.assertEqual(latest["version"], "fiat-v6.59.1")
        self.assertEqual(latest["axis"], "generation")
        self.assertEqual(latest["revision"], "delegated-task-identity")
        self.assertEqual(
            latest["digest"],
            "a54452aef0e415d7d17a548751178de0804d22af4829255b3c5d8bfe289581f1",
        )
        self.assertIn("skills#1086", latest["evidence"])
        self.assertIn(
            "`adr/refuse-location-dependent-pointers-before-a-receipt-pins-a-digest`",
            latest["evidence"],
        )
        self.assertIn("checked over the bytes it appends", latest["change"])
        self.assertIn("held target are unchanged", latest["change"])

    def test_fiat_task_identity_frontier_holds_the_audit_history_successor(self):
        ledger = (
            PLUGINS / "hexaemeron" / "skills" / "fiat" / "EVOLUTION.md"
        ).read_text(encoding="utf-8")
        self.assertEqual(field(ledger, "Current version"), "fiat-v6.90.1")
        self.assertEqual(field(ledger, "Frontier status"), "open")
        self.assertEqual(field(ledger, "Frontier revision"), "delegated-task-identity")
        self.assertEqual(field(ledger, "Current frontier"), FIAT_FRONTIER)
        self.assertEqual(field(ledger, "Next Fiat job"), FIAT_NEXT_JOB)
        latest = history_rows(ledger)[-1]
        self.assertEqual(latest["version"], "fiat-v6.90.1")
        self.assertEqual(latest["axis"], "generation")
        self.assertEqual(latest["revision"], "delegated-task-identity")
        self.assertEqual(
            latest["digest"],
            "a54452aef0e415d7d17a548751178de0804d22af4829255b3c5d8bfe289581f1",
        )
        self.assertIn("skills#1967", latest["evidence"])
        self.assertIn("test_registered_criteria_exits.py", latest["evidence"])
        self.assertIn("its pinned bytes", latest["change"])
        self.assertIn("binding already present when the child ran", latest["change"])
        concurrency = next(
            row for row in history_rows(ledger) if row["version"] == "fiat-v6.89.1"
        )
        self.assertEqual(concurrency["axis"], "generation")
        self.assertEqual(concurrency["revision"], latest["revision"])
        self.assertEqual(concurrency["digest"], latest["digest"])
        self.assertIn("skills#1649", concurrency["evidence"])
        self.assertIn("test_checkpoint_restore_concurrency.py", concurrency["evidence"])
        self.assertIn("can no longer interleave with `checkpoint restore`", concurrency["change"])
        self.assertIn("is held by another hexctl command", concurrency["change"])
        self.assertIn("never removes the destination", concurrency["change"])
        self.assertIn("The refusal classes, `MUTATING`", concurrency["change"])
        binding = next(
            row for row in history_rows(ledger) if row["version"] == "fiat-v6.88.1"
        )
        self.assertEqual(binding["axis"], "generation")
        self.assertEqual(binding["revision"], "delegated-task-identity")
        self.assertEqual(binding["digest"], latest["digest"])
        self.assertIn("skills#1648", binding["evidence"])
        self.assertIn("test_checkpoint_restore_binding.py", binding["evidence"])
        self.assertIn("stays on the directory it admitted", binding["change"])
        self.assertIn("no longer names the admitted directory", binding["change"])
        self.assertIn("removed only while a seal passes", binding["change"])
        self.assertIn("`--from`, the refusal classes", binding["change"])
        readers = next(
            row for row in history_rows(ledger) if row["version"] == "fiat-v6.87.1"
        )
        self.assertEqual(readers["axis"], "generation")
        self.assertEqual(readers["revision"], "delegated-task-identity")
        self.assertEqual(readers["digest"], latest["digest"])
        for issue in ("skills#899", "skills#901", "skills#1647"):
            self.assertIn(issue, readers["evidence"])
        self.assertIn("test_hexctl_reader_boundaries.py", readers["evidence"])
        self.assertIn("settles its boundary from the ledger tail", readers["change"])
        self.assertIn("a rename is its old and new path to both", readers["change"])
        self.assertIn("key-identifier shape", readers["change"])
        self.assertIn("the refusal itself is unchanged", readers["change"])
        credentials = next(
            row for row in history_rows(ledger) if row["version"] == "fiat-v6.86.1"
        )
        self.assertEqual(credentials["axis"], "generation")
        self.assertEqual(credentials["revision"], "delegated-task-identity")
        self.assertEqual(credentials["digest"], latest["digest"])
        self.assertIn("skills#2093", credentials["evidence"])
        self.assertIn("test_native_remote_credentials.py", credentials["evidence"])
        self.assertIn("one empty `credential.helper` reset", credentials["change"])
        self.assertIn("embeds a secret inline", credentials["change"])
        self.assertIn("refuses before origin is contacted", credentials["change"])
        self.assertIn("every local relation read keeps the unchanged", credentials["change"])
        previous = next(
            row for row in history_rows(ledger) if row["version"] == "fiat-v6.85.1"
        )
        self.assertEqual(previous["axis"], "generation")
        self.assertEqual(previous["revision"], "delegated-task-identity")
        self.assertEqual(previous["digest"], latest["digest"])
        self.assertIn("skills#2117", previous["evidence"])
        self.assertIn("test_version_relations.py", previous["evidence"])
        self.assertIn("outside the `## History` table", previous["change"])
        self.assertIn("naming the row and its physical line", previous["change"])
        self.assertIn("same parser as `done resolve-versions`", previous["change"])
        self.assertIn("no byte of any row changed", previous["change"])
        checkpoint = next(
            row for row in history_rows(ledger) if row["version"] == "fiat-v6.84.1"
        )
        self.assertEqual(checkpoint["axis"], "generation")
        self.assertEqual(checkpoint["revision"], "delegated-task-identity")
        self.assertEqual(checkpoint["digest"], latest["digest"])
        self.assertIn("skills#1378", checkpoint["evidence"])
        self.assertIn("test_gate_adapter_checkpoint.py", checkpoint["evidence"])
        self.assertIn("test_gate_commands.py", checkpoint["evidence"])
        self.assertIn("destination tree through ordinary `gate.replay`", checkpoint["change"])
        self.assertIn("declaration, join, study/runbook digests and operation flag exactly", checkpoint["change"])
        self.assertIn("Captured `source_root` and report operands remain receipt custody", checkpoint["change"])
        self.assertIn("Changed commands, source or claims refuse", checkpoint["change"])
        self.assertIn("original attempts, receipts, admission history and state stay unchanged", checkpoint["change"])
        selector = next(
            row for row in history_rows(ledger) if row["version"] == "fiat-v6.83.1"
        )
        self.assertEqual(selector["axis"], "generation")
        self.assertEqual(selector["revision"], "delegated-task-identity")
        self.assertEqual(selector["digest"], latest["digest"])
        self.assertIn("skills#1378", selector["evidence"])
        self.assertIn("test_gate_deferred_binding.py", selector["evidence"])
        self.assertIn("test_gate_adapter_checkpoint.py", selector["evidence"])
        self.assertIn("fixed gate registrations", selector["change"])
        self.assertIn("latest implemented step branch", selector["change"])
        self.assertIn("legacy and pre-push runs", selector["change"])
        current = next(
            row for row in history_rows(ledger) if row["version"] == "fiat-v6.82.1"
        )
        self.assertEqual(current["version"], "fiat-v6.82.1")
        self.assertEqual(current["axis"], "generation")
        self.assertEqual(current["revision"], "delegated-task-identity")
        self.assertEqual(current["digest"], "a54452aef0e415d7d17a548751178de0804d22af4829255b3c5d8bfe289581f1")
        self.assertIn("skills#2059", current["evidence"])
        self.assertIn("test_fiat_commit_supersession.py", current["evidence"])
        self.assertIn("audit round's `fixes_commit`", current["change"])
        self.assertIn("audit closure's `fixes_ref`", current["change"])
        abbreviated = next(row for row in history_rows(ledger) if row["version"] == "fiat-v6.81.1")
        self.assertEqual(abbreviated["axis"], "generation")
        self.assertEqual(abbreviated["digest"], current["digest"])
        self.assertIn("skills#2057", abbreviated["evidence"])
        self.assertIn("test_fiat_commit_supersession.py", abbreviated["evidence"])
        self.assertIn("abbreviated", abbreviated["change"])
        self.assertIn("at least seven characters", abbreviated["change"])
        starting = next(row for row in history_rows(ledger) if row["version"] == "fiat-v6.80.1")
        self.assertEqual(starting["axis"], "generation")
        self.assertEqual(starting["digest"], current["digest"])
        self.assertIn("skills#2042", starting["evidence"])
        self.assertIn("test_fiat_starting_commit_bindings.py", starting["evidence"])
        self.assertIn("starting commit", starting["change"])
        self.assertIn("reads no Git", starting["change"])
        prerequisites = next(row for row in history_rows(ledger) if row["version"] == "fiat-v6.79.1")
        self.assertEqual(prerequisites["axis"], "generation")
        self.assertEqual(prerequisites["digest"], current["digest"])
        self.assertIn("skills#1927", prerequisites["evidence"])
        self.assertIn("test_checkpoint_suite_prerequisites.py", prerequisites["evidence"])
        self.assertIn("never the caller's `PATH`", prerequisites["change"])
        supersession = next(row for row in history_rows(ledger) if row["version"] == "fiat-v6.78.1")
        self.assertEqual(supersession["axis"], "generation")
        self.assertEqual(supersession["digest"], current["digest"])
        self.assertIn("skills#2014", supersession["evidence"])
        self.assertIn("test_fiat_commit_supersession.py", supersession["evidence"])
        self.assertIn("old ledger remains intact", supersession["change"])
        closure = next(row for row in history_rows(ledger) if row["version"] == "fiat-v6.77.1")
        self.assertIn("task_issue_closure_cases.py", closure["evidence"])
        self.assertIn("skills#1906", closure["evidence"])
        self.assertIn("sentence punctuation", closure["change"])
        binding = next(row for row in history_rows(ledger) if row["version"] == "fiat-v6.76.1")
        self.assertIn("test_gate_deferred_binding.py", binding["evidence"])
        self.assertIn("skills#1944", binding["evidence"])
        self.assertIn("awaiting-binding", binding["change"])
        framework = next(row for row in history_rows(ledger) if row["version"] == "fiat-v6.75.1")
        self.assertIn("test_issue_filing_contract.py", framework["evidence"])
        self.assertIn("skills#1558", framework["evidence"])
        self.assertIn("older em-dash form", framework["change"])
        adapter = next(row for row in history_rows(ledger) if row["version"] == "fiat-v6.74.1")
        self.assertIn("test_gate_commands.py", adapter["evidence"])
        self.assertIn("every other gate field agrees", adapter["change"])
        study = next(row for row in history_rows(ledger) if row["version"] == "fiat-v6.73.1")
        self.assertIn("preserves attempts", study["change"])
        prior = next(row for row in history_rows(ledger) if row["version"] == "fiat-v6.72.1")
        self.assertIn("separately receipted runbook gate", prior["change"])
        linux = next(row for row in history_rows(ledger) if row["version"] == "fiat-v6.71.1")
        self.assertIn("skills#1794", linux["evidence"])
        self.assertIn("bubblewrap-seccomp", linux["change"])
        protocol = next(row for row in history_rows(ledger) if row["version"] == "fiat-v6.70.1")
        self.assertIn("skills#1676", protocol["evidence"])
        self.assertIn("record inventory", protocol["change"])
        material = next(row for row in history_rows(ledger) if row["version"] == "fiat-v6.69.1")
        self.assertIn("skills#1755", material["evidence"])
        self.assertIn("bounded material prefix", material["change"])
        carried = next(row for row in history_rows(ledger) if row["version"] == "fiat-v6.68.1")
        self.assertIn("skills#1480", carried["evidence"])
        self.assertIn(
            "refuse an unmerged step branch whose gained range holds a commit",
            carried["change"],
        )
        self.assertIn("a step whose push receipt records an early merge is excluded", carried["change"])
        self.assertIn("A cherry-picked copy under a new SHA is out of scope", carried["change"])
        self.assertIn("held target stay unchanged", carried["change"])
        self.assertIn("held target stay unchanged", current["change"])
        isolation = next(row for row in history_rows(ledger) if row["version"] == "fiat-v6.67.1")
        self.assertIn("skills#1742", isolation["evidence"])
        self.assertIn("unsigned-fixture-not-admitted", isolation["change"])
        self.assertIn("held target stay unchanged", isolation["change"])
        signing = next(row for row in history_rows(ledger) if row["version"] == "fiat-v6.66.1")
        self.assertIn("skills#1738", signing["evidence"])
        self.assertIn("canonical SSH fingerprints", signing["change"])
        self.assertIn("held target stay unchanged", signing["change"])
        demonstration = next(row for row in history_rows(ledger) if row["version"] == "fiat-v6.65.1")
        self.assertIn("skills#1273", demonstration["evidence"])
        self.assertIn("successor-controller demonstration", demonstration["change"])
        self.assertIn("does not claim semantic criterion sufficiency", demonstration["change"])
        integration = next(row for row in history_rows(ledger) if row["version"] == "fiat-v6.63.1")
        self.assertIn("skills#1665", integration["evidence"])
        self.assertIn("terminal replay pins that ref privately", integration["change"])
        self.assertIn("held target stay unchanged", integration["change"])
        directory = next(row for row in history_rows(ledger) if row["version"] == "fiat-v6.62.1")
        self.assertIn("skills#1356", directory["evidence"])
        self.assertIn("native directory checkpoint", directory["change"])
        supervisor = next(row for row in history_rows(ledger) if row["version"] == "fiat-v6.61.1")
        self.assertIn("skills#508", supervisor["evidence"])
        self.assertIn("native macOS worker supervisor", supervisor["change"])
        archive = next(row for row in history_rows(ledger) if row["version"] == "fiat-v6.60.1")
        self.assertEqual(archive["version"], "fiat-v6.60.1")
        self.assertEqual(archive["axis"], "generation")
        self.assertIn("skills#861", archive["evidence"])
        self.assertIn("checkpoint archive", archive["change"])
        self.assertIn("clean-machine transcript", archive["change"])
        latest = next(row for row in history_rows(ledger) if row["version"] == "fiat-v6.56.1")
        self.assertEqual(latest["version"], "fiat-v6.56.1")
        self.assertEqual(latest["axis"], "evolution")
        self.assertEqual(latest["revision"], "delegated-task-identity")
        self.assertEqual(
            latest["digest"],
            "a54452aef0e415d7d17a548751178de0804d22af4829255b3c5d8bfe289581f1",
        )
        self.assertIn("skills#363", latest["evidence"])
        self.assertIn("`next --task-handle` refuses", latest["change"])
        self.assertIn("skills#1212", latest["change"])
        # The signature-only generation landed under this frontier before the
        # link-gate and archive generations; it moves neither the revision nor
        # the held job.
        signature_only = next(
            row for row in history_rows(ledger) if row["version"] == "fiat-v6.58.1"
        )
        self.assertEqual(signature_only["version"], "fiat-v6.58.1")
        self.assertEqual(signature_only["axis"], "generation")
        self.assertEqual(signature_only["revision"], "delegated-task-identity")
        self.assertEqual(
            signature_only["digest"],
            "a54452aef0e415d7d17a548751178de0804d22af4829255b3c5d8bfe289581f1",
        )
        self.assertIn("skills#1135", signature_only["evidence"])
        self.assertIn("signature-only", signature_only["change"])
        self.assertIn("parity anchor", signature_only["change"])
        self.assertIn("inoculation guard commit", signature_only["change"])
        self.assertIn("web-flow refusal is unchanged", signature_only["change"])
        self.assertIn(
            "authenticated connector the same standing", signature_only["change"]
        )
        self.assertIn("Frontier unchanged", signature_only["change"])

    def test_fiat_state_shape_frontier_holds_the_task_identity_successor(self):
        ledger = (
            PLUGINS / "hexaemeron" / "skills" / "fiat" / "EVOLUTION.md"
        ).read_text(encoding="utf-8")
        rows = history_rows(ledger)
        by_version = {row["version"]: row for row in rows}
        # The rebind generation was the newest row until the task-identity
        # evolution landed, and keeps its own coverage.
        latest = by_version["fiat-v5.56.1"]
        self.assertEqual(latest["axis"], "generation")
        self.assertEqual(latest["revision"], "state-shape-validation")
        self.assertEqual(
            latest["digest"],
            "e413d6041edb34b3807a54019489605814a591f60547755f8f66f01830f643aa",
        )
        self.assertIn("skills#1264", latest["evidence"])
        self.assertIn("retained or displaced decision", latest["change"])
        self.assertIn("`amend:study` event", latest["change"])
        self.assertIn("keeps its step blocked", latest["change"])
        self.assertIn("held target are unchanged", latest["change"])
        filing_decision = by_version["fiat-v5.55.1"]
        self.assertEqual(filing_decision["axis"], "generation")
        self.assertEqual(filing_decision["revision"], "state-shape-validation")
        self.assertIn("skills#1345", filing_decision["evidence"])
        self.assertIn("routes a filed `Fiat-Required: 0`", filing_decision["change"])
        self.assertIn("fifteen-minute window", filing_decision["change"])
        self.assertIn("held target stay unchanged", filing_decision["change"])
        # Generations displaced from newest keep their own coverage: each is
        # still a transition the held frontier had to survive.
        halted_reset = by_version["fiat-v5.54.1"]
        self.assertEqual(halted_reset["axis"], "generation")
        self.assertEqual(halted_reset["revision"], "state-shape-validation")
        self.assertIn("skills#1411", halted_reset["evidence"])
        self.assertIn("retires a halted run", halted_reset["change"])
        self.assertIn("`retire` ledger entry", halted_reset["change"])
        self.assertIn("still refused", halted_reset["change"])
        self.assertIn("held target stay unchanged", halted_reset["change"])
        issue_check = by_version["fiat-v5.53.1"]
        self.assertEqual(issue_check["axis"], "generation")
        self.assertEqual(issue_check["revision"], "state-shape-validation")
        self.assertIn("Maintainer direction", issue_check["evidence"])
        self.assertIn("issue-check", issue_check["change"])
        self.assertIn("queue labels", issue_check["change"])
        self.assertIn("Sapheneia", issue_check["change"])
        self.assertIn("held target stay unchanged", issue_check["change"])
        retarget = by_version["fiat-v5.51.1"]
        self.assertEqual(retarget["axis"], "generation")
        self.assertEqual(retarget["revision"], "state-shape-validation")
        self.assertIn("skills#1085", retarget["evidence"])
        self.assertIn("skills#1110", retarget["evidence"])
        self.assertIn("retarget", retarget["change"])
        self.assertIn("into` field named the run branch", retarget["change"])
        self.assertIn("held target stay unchanged", retarget["change"])
        decision_assignment = by_version["fiat-v5.50.1"]
        self.assertEqual(decision_assignment["axis"], "generation")
        self.assertEqual(decision_assignment["revision"], "state-shape-validation")
        self.assertIn("skills#888", decision_assignment["evidence"])
        self.assertIn("decision-assignment", decision_assignment["change"])
        self.assertIn("Hypomnema", decision_assignment["change"])
        self.assertIn("without assigning numbers", decision_assignment["change"])
        self.assertIn("held target stay unchanged", decision_assignment["change"])
        early_merge = by_version["fiat-v5.49.1"]
        self.assertEqual(early_merge["axis"], "generation")
        self.assertEqual(early_merge["revision"], "state-shape-validation")
        self.assertIn("skills#1021", early_merge["evidence"])
        self.assertIn("ADR-068", early_merge["evidence"])
        self.assertIn("early_merge", early_merge["change"])
        self.assertIn("reachable from the run branch", early_merge["change"])
        self.assertIn("replacement pull request", early_merge["change"])
        self.assertIn("held target stay unchanged", early_merge["change"])
        repo_suite = by_version["fiat-v5.48.1"]
        self.assertEqual(repo_suite["axis"], "generation")
        self.assertEqual(repo_suite["revision"], "state-shape-validation")
        self.assertIn("skills#1067", repo_suite["evidence"])
        self.assertIn("repo_suite", repo_suite["change"])
        self.assertIn("check-map-v1", repo_suite["change"])
        self.assertIn("held target stay unchanged", repo_suite["change"])
        issue_contract = by_version["fiat-v5.47.1"]
        self.assertEqual(issue_contract["axis"], "generation")
        self.assertEqual(issue_contract["revision"], "state-shape-validation")
        self.assertIn("ADR-067", issue_contract["evidence"])
        self.assertIn("Fiat-Required", issue_contract["change"])
        self.assertIn("carryover", issue_contract["change"])
        self.assertIn("issue-check", issue_contract["change"])
        self.assertIn("held target stay unchanged", issue_contract["change"])
        prose_packet = by_version["fiat-v5.46.1"]
        self.assertEqual(prose_packet["axis"], "generation")
        self.assertEqual(prose_packet["revision"], "state-shape-validation")
        self.assertIn("skills#972", prose_packet["evidence"])
        self.assertIn("ADR-065", prose_packet["evidence"])
        self.assertIn("PROSE_PATHS_MAX", prose_packet["change"])
        self.assertIn("GIT_PATHS_MAX", prose_packet["change"])
        self.assertIn("held issue 363 job is untouched", prose_packet["change"])
        design_evidence = by_version["fiat-v5.45.1"]
        self.assertEqual(design_evidence["axis"], "generation")
        self.assertEqual(design_evidence["revision"], "state-shape-validation")
        self.assertIn("skills#1000", design_evidence["evidence"])
        self.assertIn("ADR-061", design_evidence["evidence"])
        self.assertIn("contracts.design_evidence", design_evidence["change"])
        self.assertIn("States without the marker", design_evidence["change"])
        checkpoint = by_version["fiat-v5.44.1"]
        self.assertIn("retiring the Google Drive", checkpoint["evidence"])
        self.assertIn("fixed local store", checkpoint["change"])
        self.assertIn("former waiver", checkpoint["change"])
        self.assertIn("directly to one another", checkpoint["change"])
        compatibility = by_version["fiat-v5.43.1"]
        self.assertIn("skills#909", compatibility["evidence"])
        self.assertIn("portable relative paths", compatibility["change"])
        self.assertIn("fiat-v5.37.1", compatibility["change"])
        amendment_check = by_version["fiat-v5.42.1"]
        self.assertIn("skills#497", amendment_check["evidence"])
        self.assertIn(
            "next-generation-after-integration-base", amendment_check["change"]
        )
        step_extensions = by_version["fiat-v5.41.1"]
        self.assertEqual(step_extensions["version"], "fiat-v5.41.1")
        self.assertIn("skills#923", step_extensions["evidence"])
        self.assertIn(
            "fiat-step-branch-extensions-study.md", step_extensions["evidence"]
        )
        self.assertIn(
            "fiat-step-branch-extensions-runbook.md", step_extensions["evidence"]
        )
        self.assertIn("ADR-021", step_extensions["evidence"])
        sync_guard = by_version["fiat-v5.40.1"]
        self.assertEqual(sync_guard["version"], "fiat-v5.40.1")
        self.assertIn("skills#891", sync_guard["evidence"])
        self.assertIn("ADR-057", sync_guard["evidence"])
        complete_graph = by_version["fiat-v5.39.1"]
        self.assertEqual(complete_graph["version"], "fiat-v5.39.1")
        self.assertIn("skills#889", complete_graph["evidence"])
        self.assertIn("ADR-056", complete_graph["evidence"])
        authorship_bound = by_version["fiat-v5.38.1"]
        self.assertEqual(authorship_bound["version"], "fiat-v5.38.1")
        self.assertIn("skills#906", authorship_bound["evidence"])
        self.assertIn("skills#903", authorship_bound["evidence"])
        self.assertIn("ADR-052", authorship_bound["evidence"])
        relation_bound = by_version["fiat-v5.37.1"]
        self.assertEqual(relation_bound["version"], "fiat-v5.37.1")
        self.assertIn("skills#556", relation_bound["evidence"])
        self.assertIn("ADR-006", relation_bound["evidence"])
        self.assertIn("fiat-version-relations", relation_bound["evidence"])
        path_bound = by_version["fiat-v5.36.1"]
        self.assertEqual(path_bound["version"], "fiat-v5.36.1")
        self.assertIn("skills/issues/774", path_bound["evidence"])
        self.assertIn("ADR-049", path_bound["evidence"])
        self.assertIn("fiat-integration-path-bound-study.md", path_bound["evidence"])
        self.assertIn("fiat-integration-path-bound-runbook.md", path_bound["evidence"])
        self.assertIn("INTEGRATION_PATHS_MAX", path_bound["change"])
        self.assertIn("GIT_PATHS_MAX", path_bound["change"])
        self.assertIn("held issue 363 job is untouched", path_bound["change"])
        capsule = by_version["fiat-v5.35.1"]
        self.assertEqual(capsule["version"], "fiat-v5.35.1")
        self.assertIn("skills/issues/557", capsule["evidence"])
        self.assertIn("ADR-028", capsule["evidence"])
        self.assertIn("fiat-controller-checkpoint-study.md", capsule["evidence"])
        self.assertIn("fiat-controller-checkpoint-runbook.md", capsule["evidence"])
        self.assertIn("checkpoint export", capsule["change"])
        self.assertIn("checkpoint restore", capsule["change"])
        self.assertIn("same ledger", capsule["change"])
        config_guard = by_version["fiat-v5.34.1"]
        self.assertEqual(config_guard["version"], "fiat-v5.34.1")
        self.assertIn("Creator direction, 2026-08-29", config_guard["evidence"])
        self.assertIn("audit.max_rounds", config_guard["evidence"])
        earlier = by_version["fiat-v5.33.1"]
        self.assertEqual(earlier["version"], "fiat-v5.33.1")
        self.assertIn("Creator direction, 2026-08-28", earlier["evidence"])
        self.assertIn("completed run", earlier["evidence"])
        integrated = by_version["fiat-v5.32.1"]
        self.assertEqual(integrated["version"], "fiat-v5.32.1")
        self.assertIn("skills/issues/710", integrated["evidence"])
        self.assertIn("issuecomment-5451995033", integrated["evidence"])
        base_fix = by_version["fiat-v5.31.1"]
        self.assertEqual(base_fix["version"], "fiat-v5.31.1")
        self.assertIn("skills/issues/710", base_fix["evidence"])
        self.assertIn("ADR-044", base_fix["evidence"])
        published = by_version["fiat-v5.30.1"]
        self.assertEqual(published["version"], "fiat-v5.30.1")
        self.assertIn("skills/issues/622", published["evidence"])
        self.assertIn("Creator direction, 2026-08-27", published["evidence"])
        checkpoint = by_version["fiat-v5.29.1"]
        self.assertEqual(checkpoint["version"], "fiat-v5.29.1")
        self.assertIn("issuecomment-5435028801", checkpoint["evidence"])
        self.assertIn("issuecomment-5435304048", checkpoint["evidence"])
        base_head = by_version["fiat-v5.28.1"]
        self.assertEqual(base_head["version"], "fiat-v5.28.1")
        self.assertIn("skills/issues/608", base_head["evidence"])
        self.assertIn("fiat-integrate-base-head-study.md", base_head["evidence"])
        self.assertIn("fiat-integrate-base-head-runbook.md", base_head["evidence"])

    def test_protasis_amendment_frontier_closes_mature(self):
        ledger = (
            PLUGINS / "hexaemeron" / "skills" / "protasis" / "EVOLUTION.md"
        ).read_text(encoding="utf-8")
        self.assertEqual(field(ledger, "Current version"), "protasis-v6.20.1")
        self.assertEqual(field(ledger, "Frontier status"), "mature")
        self.assertEqual(field(ledger, "Frontier revision"), "success-criteria-evidence-join")
        self.assertEqual(field(ledger, "Current frontier"), PROTASIS_FRONTIER)
        self.assertEqual(field(ledger, "Next Fiat job"), "None -- mature")
        by_version = {row["version"]: row for row in history_rows(ledger)}
        closed = by_version["protasis-v6.13.1"]
        self.assertEqual(closed["axis"], "evolution")
        self.assertIn("skills#1273", closed["evidence"])
        self.assertIn("joined demonstration", closed["evidence"])
        self.assertIn("does not claim criterion sufficiency", closed["change"])
        canonical = "|".join((field(ledger, "Frontier status"), field(ledger, "Frontier revision"), field(ledger, "Current frontier"), field(ledger, "Next Fiat job"))) + "\n"
        self.assertEqual(closed["digest"], hashlib.sha256(canonical.encode()).hexdigest())
        reopened = by_version["protasis-v5.13.1"]
        self.assertEqual(reopened["axis"], "epoch")
        self.assertIn("skills/issues/1273", reopened["evidence"])
        self.assertIn("2026-09-15", reopened["evidence"])
        self.assertIn("Reopens", reopened["change"])
        self.assertNotEqual(reopened["digest"], by_version["protasis-v5.12.0"]["digest"])
        prior_line = f"mature|amendment-block-check|{PROTASIS_FRONTIER}|{PROTASIS_NEXT_JOB}\n"
        self.assertEqual(
            by_version["protasis-v5.12.0"]["digest"],
            hashlib.sha256(prior_line.encode("utf-8")).hexdigest(),
        )
        current = by_version["protasis-v5.13.1"]
        self.assertIn("skills#1273", current["evidence"])
        self.assertIn("Reopens", current["change"])
        current = by_version["protasis-v5.12.0"]
        self.assertIn("skills#508", current["evidence"])
        self.assertIn("inert command-interface", current["change"])
        latest = by_version["protasis-v5.11.0"]
        self.assertEqual(latest["version"], "protasis-v5.11.0")
        self.assertEqual(latest["axis"], "generation")
        self.assertEqual(latest["revision"], "amendment-block-check")
        self.assertEqual(
            latest["digest"],
            "ca34e050ea7b11b33b1fa1f9575e398f481e20a6e33c7f4edc85cad0d19d5299",
        )
        self.assertIn("known-failure-inoculation-study.md", latest["evidence"])
        self.assertIn("known-failure-inoculation/runbook.md", latest["evidence"])
        self.assertIn("protasis-known-failure-inventory/v1", latest["change"])
        self.assertIn("known-failure-inoculation/proof.md", latest["evidence"])
        self.assertIn("manual bootstrap procedure", latest["change"])
        prior_generation = by_version["protasis-v5.10.0"]
        self.assertEqual(prior_generation["version"], "protasis-v5.10.0")
        self.assertEqual(prior_generation["axis"], "generation")
        self.assertIn("skills#1000", prior_generation["evidence"])
        self.assertIn("ADR-061", prior_generation["evidence"])
        self.assertIn("protasis-design-evidence/v1", prior_generation["change"])
        prior = by_version["protasis-v5.9.0"]
        self.assertEqual(prior["version"], "protasis-v5.9.0")
        self.assertEqual(prior["axis"], "evolution")
        self.assertIn("skills#497", prior["evidence"])
        self.assertIn("S008", prior["change"])

    def test_elenchus_parent_guard_generation_stays_inside_its_mature_frontier(self):
        """The third ledger this run declares, and the only one Fiat calls into.

        Elenchus runs the guard; Fiat owns the Git binding, the numeric
        admission and the receipt. A row that let those drift into Elenchus
        would move the boundary the guard contract rests on, so the mature
        frontier fields are asserted beside the candidate row rather than
        left to the ledger's own header.
        """
        ledger = (
            PLUGINS / "hexaemeron" / "skills" / "elenchus" / "EVOLUTION.md"
        ).read_text(encoding="utf-8")
        self.assertEqual(field(ledger, "Current version"), "elenchus-v1.11.0")
        self.assertEqual(field(ledger, "Frontier status"), "mature")
        self.assertEqual(
            field(ledger, "Frontier revision"), "observed-failure-root-cause"
        )
        self.assertEqual(field(ledger, "Current frontier"), ELENCHUS_FRONTIER)
        self.assertEqual(field(ledger, "Next Fiat job"), "None -- mature")
        latest = next(
            row for row in history_rows(ledger)
            if row["version"] == "elenchus-v1.6.0"
        )
        self.assertEqual(latest["version"], "elenchus-v1.6.0")
        self.assertEqual(latest["axis"], "generation")
        self.assertEqual(latest["revision"], "observed-failure-root-cause")
        self.assertEqual(
            latest["digest"],
            "08e77bae576b3351d6f38e60ce9da88327014bcaa7459e319b8e51d79caeda8b",
        )
        self.assertIn("known-failure-inoculation-study.md", latest["evidence"])
        self.assertIn("test_guard_evidence.py", latest["evidence"])
        self.assertIn("known-failure-inoculation/proof.md", latest["evidence"])
        self.assertIn("elenchus-parent-guard-evidence", latest["change"])
        self.assertIn("Fiat retains ownership", latest["change"])
        self.assertIn("manual bootstrap procedure", latest["change"])

    def test_history_rows_accept_compact_list(self):
        digest = "a" * 64
        rows = history_rows(
            f"- `example-v0.1.0` | baseline | `held-job` | `{digest}` | "
            "[evidence](README.md) | Versioning starts here."
        )
        self.assertEqual(
            rows,
            [
                {
                    "version": "example-v0.1.0",
                    "axis": "baseline",
                    "revision": "held-job",
                    "digest": digest,
                    "evidence": "[evidence](README.md)",
                    "change": "Versioning starts here.",
                }
            ],
        )

    def test_every_governed_skill_has_a_ledger(self):
        for skill, directory in governed_skills():
            with self.subTest(skill=skill):
                self.assertTrue(
                    (directory / "EVOLUTION.md").is_file(),
                    f"{directory} has no EVOLUTION.md; add one or list it as ungoverned",
                )
                self.assertIn(
                    "[EVOLUTION.md](EVOLUTION.md)",
                    (directory / "SKILL.md").read_text(encoding="utf-8"),
                )

    def test_skill_metadata_matches_current_ledger_version(self):
        for skill, directory in governed_skills():
            instructions = (directory / "SKILL.md").read_text(encoding="utf-8")
            ledger = (directory / "EVOLUTION.md").read_text(encoding="utf-8")
            with self.subTest(skill=skill):
                metadata = re.search(r'(?m)^  version: "(\d+\.\d+\.\d+)"$', instructions)
                self.assertIsNotNone(metadata, f"{skill} has no metadata.version")
                self.assertEqual(
                    field(ledger, "Current version"), f"{skill}-v{metadata.group(1)}"
                )

    def test_current_frontier_digest_matches_latest_history_row(self):
        for skill, directory in governed_skills():
            ledger = (directory / "EVOLUTION.md").read_text(encoding="utf-8")
            canonical = "|".join(
                (
                    field(ledger, "Frontier status"),
                    field(ledger, "Frontier revision"),
                    field(ledger, "Current frontier"),
                    field(ledger, "Next Fiat job"),
                )
            ) + "\n"
            rows = history_rows(ledger)
            with self.subTest(skill=skill):
                self.assertGreaterEqual(len(rows), 1)
                self.assertEqual(rows[-1]["version"], field(ledger, "Current version"))
                self.assertEqual(rows[-1]["revision"], field(ledger, "Frontier revision"))
                self.assertEqual(
                    rows[-1]["digest"],
                    hashlib.sha256(canonical.encode("utf-8")).hexdigest(),
                )

    def test_history_axes_enforce_independent_counters_and_frontier_hold(self):
        for skill, directory in governed_skills():
            ledger = (directory / "EVOLUTION.md").read_text(encoding="utf-8")
            rows = history_rows(ledger)
            with self.subTest(skill=skill):
                self.assertEqual(rows[0]["axis"], "baseline")
            previous = rows[0]
            previous_version = version_parts(rows[0]["version"], skill)
            for row in rows[1:]:
                current_version = version_parts(row["version"], skill)
                with self.subTest(skill=skill, version=row["version"]):
                    if row["axis"] == "evolution":
                        self.assertEqual(
                            current_version,
                            (previous_version[0] + 1, previous_version[1], previous_version[2]),
                        )
                        self.assertNotEqual(row["digest"], previous["digest"])
                    elif row["axis"] == "generation":
                        self.assertEqual(
                            current_version,
                            (previous_version[0], previous_version[1] + 1, previous_version[2]),
                        )
                        self.assertEqual(row["revision"], previous["revision"])
                        self.assertEqual(row["digest"], previous["digest"])
                    elif row["axis"] == "epoch":
                        self.assertEqual(
                            current_version,
                            (previous_version[0], previous_version[1], previous_version[2] + 1),
                        )
                        if row["digest"] != previous["digest"]:
                            self.assertIn(
                                "reopen", (row["evidence"] + row["change"]).lower()
                            )
                previous = row
                previous_version = current_version

    def test_mature_frontiers_have_no_next_job(self):
        for skill, directory in governed_skills():
            ledger = (directory / "EVOLUTION.md").read_text(encoding="utf-8")
            status = field(ledger, "Frontier status")
            with self.subTest(skill=skill):
                self.assertIn(status, {"open", "mature"})
                if status == "mature":
                    self.assertEqual(field(ledger, "Next Fiat job"), "None -- mature")
                else:
                    self.assertNotEqual(field(ledger, "Next Fiat job"), "None -- mature")

    def test_declared_inputs_blocks_hold_over_every_governed_ledger(self):
        for skill, directory in governed_skills():
            ledger = (directory / "EVOLUTION.md").read_text(encoding="utf-8")
            with self.subTest(skill=skill):
                self.assertEqual(declared_inputs_defects(ledger), [])

    def test_ledgers_cite_the_versioning_contract(self):
        policy = (PLUGINS / "hexaemeron" / "skills" / "VERSIONING.md").resolve()
        for skill, directory in governed_skills():
            ledger_path = directory / "EVOLUTION.md"
            ledger = ledger_path.read_text(encoding="utf-8")
            match = re.search(r"(?m)^Policy: \[[^\]]+\]\(([^)]+)\)$", ledger)
            with self.subTest(skill=skill):
                self.assertIsNotNone(match, f"{skill} ledger cites no policy")
                self.assertEqual((ledger_path.parent / match.group(1)).resolve(), policy)


class DeclaredInputsSpecimenTests(unittest.TestCase):
    """One refusal per risk-register entry, each on a real ledger's bytes.

    Two of these are faults measured before any rule existed. A block above
    the header bullets splits two readers of the same field, and an unclosed
    block hides the History heading from the reader that walks unfenced
    lines. Both are reachable through an ordinary editing mistake.
    """

    def test_a_well_formed_block_is_accepted(self):
        text = specimen("well-formed-block.md", "after-header-bullets")
        self.assertEqual(declared_inputs_defects(text), [])
        self.assertEqual(unfenced_field(text, "Frontier status"), "mature")
        self.assertEqual(history_rows(text), history_rows(kronos_ledger()))

    def test_a_carried_block_moves_neither_reader_nor_the_digest(self):
        """The claim VERSIONING.md makes, measured on a ledger that carries one.

        The case above proves the 27 ledgers that carry no block keep their
        digests, which is a weaker thing: a block absent from every one of
        them cannot move anything. This drives the same four fields through
        both readers on a ledger that does carry a block.
        """
        text = specimen("well-formed-block.md", "after-header-bullets")
        for name in FRONTIER_FIELDS:
            with self.subTest(field=name):
                self.assertEqual(field(text, name), unfenced_field(text, name))
                self.assertEqual(field(text, name), field(kronos_ledger(), name))
        canonical = "|".join(field(text, name) for name in FRONTIER_FIELDS) + "\n"
        self.assertEqual(
            hashlib.sha256(canonical.encode("utf-8")).hexdigest(),
            history_rows(text)[-1]["digest"],
        )

    def test_a_second_declared_inputs_block_is_refused(self):
        defects = declared_inputs_defects(
            specimen("duplicate-block.md", "after-header-bullets")
        )
        self.assertEqual(len(defects), 1, defects)
        self.assertIn("V002", defects[0])

    def test_a_block_above_the_header_bullets_is_refused(self):
        defects = declared_inputs_defects(
            specimen("well-formed-block.md", "above-header-bullets")
        )
        self.assertEqual(len(defects), 1, defects)
        self.assertIn("V003", defects[0])

    def test_a_block_below_the_history_heading_is_refused(self):
        defects = declared_inputs_defects(
            specimen("well-formed-block.md", "after-history")
        )
        self.assertEqual(len(defects), 1, defects)
        self.assertIn("V004", defects[0])

    def test_a_shadowing_row_is_refused_and_splits_two_readers(self):
        text = specimen("header-shadowing-block.md", "above-header-bullets")
        codes = sorted({defect.split()[0] for defect in declared_inputs_defects(text)})
        self.assertEqual(codes, ["V003", "V005"])
        # The measured split. A reader searching the whole document finds the
        # fenced row; one walking unfenced lines finds the real field. The
        # digest case above also trips on this specimen, but it reports a
        # mismatched hash rather than the row that caused it.
        self.assertEqual(field(text, "Frontier status"), "open")
        self.assertEqual(unfenced_field(text, "Frontier status"), "mature")
        shadowed = "|".join(
            (
                field(text, "Frontier status"),
                field(text, "Frontier revision"),
                field(text, "Current frontier"),
                field(text, "Next Fiat job"),
            )
        ) + "\n"
        self.assertNotEqual(
            hashlib.sha256(shadowed.encode("utf-8")).hexdigest(),
            history_rows(text)[-1]["digest"],
        )

    def test_an_unclosed_block_is_refused_and_hides_the_history_heading(self):
        text = specimen("unclosed-fence-block.md", "after-header-bullets")
        defects = declared_inputs_defects(text)
        self.assertEqual(len(defects), 1, defects)
        self.assertIn("V001", defects[0])
        # The measured hiding. hexctl reads history from unfenced lines and
        # refuses with "has no History section", while a scan over every line
        # still returns each row the ledger records.
        self.assertNotIn("## History", [line for _, line in unfenced_lines(text)])
        self.assertEqual(history_rows(text), history_rows(kronos_ledger()))

    def test_a_row_outside_the_field_contract_is_refused(self):
        defects = declared_inputs_defects(
            specimen("row-shape-block.md", "after-header-bullets")
        )
        codes = sorted({defect.split()[0] for defect in defects})
        self.assertEqual(codes, ["V006", "V007", "V008", "V009", "V010", "V011"])

    def test_a_block_past_its_caps_is_refused(self):
        defects = declared_inputs_defects(
            specimen("unbounded-block.md", "after-header-bullets")
        )
        codes = sorted({defect.split()[0] for defect in defects})
        self.assertEqual(codes, ["V012", "V013", "V014", "V015"])


if __name__ == "__main__":
    unittest.main()
