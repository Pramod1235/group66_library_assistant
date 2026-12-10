"""Collect local Phase I documentation evidence without changing application code.
Run from repository root: python -B docs/submission/evidence/collect_local_evidence.py
Not a substitute for BITS Prayogshala execution or individual contribution evidence.
"""
import hashlib
import importlib.metadata
import json
import platform
import sqlite3
import subprocess
import sys
import tempfile
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from app.conversation import reply
from app.database import connect, seed_demo

manifest = {
    'evidence_scope': 'Local Windows execution; not Prayogshala',
    'collected_utc': datetime.now(timezone.utc).isoformat(),
    'python': sys.version,
    'platform': platform.platform(),
    'sqlite': sqlite3.sqlite_version,
    'git_head': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
    'tracked_app_tests_diff': subprocess.check_output(['git', 'diff', 'HEAD', '--', 'app', 'tests'], cwd=ROOT, text=True),
    'active_conversation': str(ROOT / 'app' / 'conversation.py'),
    'fixture_clock': '2026-01-10; overdue fixture advances to 2026-01-13',
    'packages': {},
    'source_sha256': {},
    'runs': {},
}
for package in ('fastapi', 'uvicorn'):
    try:
        manifest['packages'][package] = importlib.metadata.version(package)
    except importlib.metadata.PackageNotFoundError:
        manifest['packages'][package] = 'not installed'
for rel in ('app/database.py', 'app/library.py', 'app/conversation.py', 'app/main.py', 'app/cli.py', 'app/demo.py', 'tests/test_library.py', 'requirements.txt'):
    manifest['source_sha256'][rel] = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()

for name, args in (
    ('unittest', ['-m', 'unittest', 'discover', '-s', 'tests', '-v']),
    ('demo', ['-m', 'app.demo']),
):
    command = [sys.executable, '-B', '-X', 'utf8', *args]
    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, encoding='utf-8')
    filename = name + '_local.txt'
    (OUT / filename).write_text(result.stdout + result.stderr, encoding='utf-8')
    manifest['runs'][name] = {'command': command, 'exit_code': result.returncode, 'output': filename}
    print(name + ': exit=' + str(result.returncode))
    print(result.stdout + result.stderr)

records = []
with tempfile.TemporaryDirectory() as folder:
    db = Path(folder) / 'probe.db'
    seed_demo(db)
    today = date(2026, 1, 10)
    def ask(case, session, message):
        answer = reply(session, message, db, today)
        records.append({'case': case, 'session': session, 'input': message, 'actual_reply': answer})
        return answer
    ambiguous = ask('CQ01_ambiguity', 'ambiguous', 'Reserve a projector')
    invalid = ask('CQ02_invalid_member', 'invalid', 'Lend P01-2 to M999')
    corrected = ask('CQ02_fresh_request_recovery', 'invalid', 'Lend P01-2 to M001 for 2 days')
    ask('CQ03_session_A', 'A', 'Reserve R01-1')
    ask('CQ03_session_B', 'B', 'Reserve D01-1')
    ask('CQ03_session_A', 'A', 'M001')
    ask('CQ03_session_B', 'B', 'M002')
    ask('CQ03_session_A', 'A', '2026-01-24')
    ask('CQ03_session_B', 'B', '2026-01-24')
    answer_a = ask('CQ03_session_A', 'A', '2026-01-26')
    answer_b = ask('CQ03_session_B', 'B', '2026-01-26')
    condition_query = ask('GAP01_condition_listing', 'condition', 'Show damaged equipment')
    ask('GAP02_date_correction', 'correction', 'Reserve S01-1 for M001 from 2026-01-01 to 2026-01-03')
    correction = ask('GAP02_date_correction', 'correction', '2026-01-24 to 2026-01-26')
    with connect(db) as connection:
        loan_rows = [dict(row) for row in connection.execute('SELECT * FROM loans')]
        reservation_rows = [dict(row) for row in connection.execute('SELECT * FROM reservations')]
    checks = {
        'CQ01_clarifies_missing_copy': 'copy ID' in ambiguous,
        'CQ02_invalid_member_rejected': 'does not exist' in invalid,
        'CQ02_complete_replacement_request_succeeds': 'Loan 1 recorded' in corrected and len(loan_rows) == 1,
        'CQ03_session_isolation': any(r['copy_id'] == 'R01-1' and r['member_id'] == 'M001' for r in reservation_rows) and any(r['copy_id'] == 'D01-1' and r['member_id'] == 'M002' for r in reservation_rows),
        'GAP01_condition_listing_supported': 'I can check inventory' not in condition_query and 'could not' not in condition_query.lower(),
        'GAP02_date_only_correction_retains_context': 'confirmed' in correction,
    }
    payload = {'scope': 'Supplementary local probes, not a general language benchmark', 'records': records, 'checks': checks, 'loans': loan_rows, 'reservations': reservation_rows}
    (OUT / 'conversation_probes_local.json').write_text(json.dumps(payload, indent=2), encoding='utf-8')
    manifest['runs']['conversation_probes'] = {'output': 'conversation_probes_local.json', 'checks': checks}
    print('Supplementary checks:', json.dumps(checks))

(OUT / 'environment_local.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
if any(manifest['runs'][name]['exit_code'] != 0 for name in ('unittest', 'demo')):
    raise SystemExit(1)
