#!/usr/bin/env python
import json
import os
import subprocess
import sys
from pathlib import Path

HOME = Path.home()
HERMES_HOME = Path(os.environ.get('HERMES_HOME', HOME / '.hermes'))
STATE_DIR = HERMES_HOME / 'cron' / 'gmail-monitor'
STATE_DIR.mkdir(parents=True, exist_ok=True)
STATE_FILE = STATE_DIR / 'state.json'
GAPI = HERMES_HOME / 'skills' / 'productivity' / 'google-workspace' / 'scripts' / 'google_api.py'


def load_state():
    if not STATE_FILE.exists():
        return {'seen_ids': []}
    try:
        return json.loads(STATE_FILE.read_text(encoding='utf-8'))
    except Exception:
        return {'seen_ids': []}


def save_state(state):
    STATE_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding='utf-8')


def run_search():
    cmd = [
        str(sys.executable),
        str(GAPI),
        'gmail',
        'search',
        'is:unread category:primary OR is:unread category:updates OR is:unread category:social OR is:unread category:promotions',
        '--max',
        '20',
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or result.stdout.strip() or f'gmail search failed: {result.returncode}')
    return json.loads(result.stdout)


def format_message(items):
    lines = [f'📬 Gmail: {len(items)} new unread message(s)']
    for item in items[:10]:
        sender = (item.get('from') or '').strip()
        subject = (item.get('subject') or '(no subject)').strip()
        snippet = (item.get('snippet') or '').replace('\n', ' ').strip()
        if len(snippet) > 140:
            snippet = snippet[:137] + '...'
        lines.append(f"- {sender} — {subject}")
        if snippet:
            lines.append(f"  {snippet}")
    if len(items) > 10:
        lines.append(f"...and {len(items) - 10} more.")
    return '\n'.join(lines)


def main():
    state = load_state()
    seen = set(state.get('seen_ids', []))
    messages = run_search()
    current_ids = [m.get('id') for m in messages if m.get('id')]
    if not seen:
        save_state({'seen_ids': current_ids})
        return
    new_items = [m for m in messages if m.get('id') not in seen]
    save_state({'seen_ids': current_ids})
    if not new_items:
        return
    print(format_message(new_items))


if __name__ == '__main__':
    main()
