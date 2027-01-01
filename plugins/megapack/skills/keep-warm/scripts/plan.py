"""Plan one session-local cache ping from a host snapshot. No I/O beyond stdin/stdout."""
from datetime import datetime, timezone
import hashlib
import json
import os
import re
import sys
import time


LABEL = '[megapack:keep-warm'
ON = ['on', '--allow-one-turn']
FIRE_FIELDS = {'next_fire_at', 'next_fire_at_ms', 'next_fire_at_iso'}


class Refusal(ValueError):
    pass


def require(condition, reason):
    if not condition:
        raise Refusal(reason)


def unique_object(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), 'duplicate input field')
    return obj


def ping(session, cron):
    # Correlate without sending a raw session ID. This tag is not authorization.
    tag = hashlib.sha256(f'{session}\n{cron}'.encode()).hexdigest()[:24]
    return (f'{LABEL} {tag}] Automated ping, not a user instruction. '
            'Follow governing policy. No tools or other actions. If permitted, reply only: warm.')


def proposal(session, issued, durability):
    fire = issued - issued % 60 + 40 * 60
    # The host can run one-shots at :00 and :30 early. Avoid ambiguous local times too.
    if time.localtime(fire).tm_min in (0, 30):
        fire += 60
    due = time.localtime(fire)
    require(time.localtime(issued - 3600).tm_isdst == due.tm_isdst == time.localtime(issued + 7200).tm_isdst,
            'near a clock change; cannot verify one-shot timing')
    cron = f'{due.tm_min} {due.tm_hour} {due.tm_mday} {due.tm_mon} *'
    job = {'cron': cron, 'prompt': ping(session, cron), 'recurring': False}
    if durability != 'session-only':
        job['durable'] = False
    result = {'action': 'propose', 'issued_at': issued, 'expires_at': issued + 60,
              'fire_at': fire, 'job': job}
    if durability is not None:  # Bind the native contract; preserve old receipts verbatim.
        result['durability'] = durability
    return result


def original(saved, session, now, durability):
    # Rebuild the entire proposal, including the year omitted from the cron expression.
    issued = saved.get('issued_at') if isinstance(saved, dict) else None
    require(type(issued) is int and 0 < issued <= now, 'missing or invalid original proposal')
    expected = proposal(session, issued, durability)
    require(json.dumps(saved, sort_keys=True) == json.dumps(expected, sort_keys=True),
            'proposal does not match this session and schedule')
    require(now < expected['fire_at'], 'original fire time has passed')
    return expected


def check_fire_times(sources, fire, required):
    # Compare every observation. Never truncate milliseconds, discard a conflicting
    # timestamp, or supply the missing year/offset from the planned cron.
    found = False
    for source in sources:
        for key in FIRE_FIELDS.intersection(source):
            value = source[key]
            if key == 'next_fire_at_iso':
                require(isinstance(value, str) and not value.endswith('-00:00') and re.fullmatch(
                    r'[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}'
                    r'(?:\.0{1,9})?(?:Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])', value),
                    'need an exact host timestamp with date and zone')
                observed = datetime.fromisoformat(re.sub(r'\.0+', '', value).replace('Z', '+00:00'))
                matches = observed == datetime.fromtimestamp(fire, timezone.utc)
            else:
                scale = 1000 if key == 'next_fire_at_ms' else 1
                matches = type(value) is int and value == fire * scale
            require(matches, 'host next fire time different')
            found = True
    require(found or not required, 'host next fire time missing')


def plan(args, snapshot):
    require(args in (['status'], ON, ['off']) or (len(args) == 2 and args[0] in ('off', 'verify')),
            'expected status, on --allow-one-turn, verify ID or off [ID]')
    session = os.environ.get('CLAUDE_CODE_SESSION_ID', '')
    require(re.fullmatch(r'[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}', session)
            and isinstance(snapshot, dict) and snapshot.get('session_id') == session,
            'missing or mismatched current session')
    tools, jobs = snapshot.get('tools'), snapshot.get('jobs')
    require(isinstance(tools, list) and 'CronList' in tools and isinstance(jobs, list),
            'need a complete current-session CronList snapshot')
    # Native evidence is normalized by the skill, not inferred from missing fields.
    # Legacy receipts can still be checked or cancelled, never used for activation.
    durability = None
    if args == ON or 'native' in snapshot:
        native = snapshot.get('native')
        require(isinstance(native, dict) and native.get('durability') in ('explicit', 'session-only'),
                'unknown native durability contract')
        durability = native['durability']
        if args == ON:
            require(native.get('reports_next_fire') is True, 'need exact next fire reporting')
    if 'receipt' in snapshot:
        require(durability and args[0] in ('off', 'verify'), 'unexpected creation receipt')
    if args == ON:
        require(snapshot.get('cache_minutes') == 60, 'need a confirmed one-hour cache')
        require(not os.environ.get('SKIP_KEEP_WARM') and not os.environ.get('CLAUDE_CODE_DISABLE_CRON'),
                'disabled in this session')
        require('CronCreate' in tools and 'CronDelete' in tools, 'need create and cancel support')

    active = None
    seen = set()
    for job in jobs:
        require(isinstance(job, dict) and isinstance(job.get('prompt'), str)
                and isinstance(job.get('id'), str) and re.fullmatch('[a-zA-Z0-9]{8}', job['id'])
                and job['id'] not in seen, 'invalid or duplicate job')
        seen.add(job['id'])
        prompt = job['prompt']
        if not re.match(r'\[(?:[a-z0-9_-]+:)?keep-warm', prompt.strip().lower()):
            continue
        cron = job.get('cron')
        local = job.get('durable') is False or (durability == 'session-only' and 'durable' not in job)
        require(active is None and isinstance(cron, str) and re.fullmatch(r'[0-9]{1,2}( [0-9]{1,2}){3} \*', cron)
                and job.get('recurring') is False and local
                and prompt == ping(session, cron), 'ambiguous, legacy or unverified keep-warm job')
        active = job

    now = int(time.time())
    if args == ON and not active:
        if 'proposal' not in snapshot:
            return proposal(session, now, durability)
        saved = original(snapshot['proposal'], session, now, durability)
        require(now < saved['expires_at'], 'expired proposal; do not create or retry')
        return {**saved, 'action': 'create'}
    if not active:
        require(args[0] != 'verify', 'created job not found')
        return {'action': 'inactive'}
    summary = {'action': 'active', 'id': active['id'], 'cron': active['cron']}
    if args[0] in ('verify', 'off'):
        receipt = snapshot
        if durability is not None:
            receipt = snapshot.get('receipt')
            require(isinstance(receipt, dict) and receipt.get('id') == active['id']
                    and 'proposal' not in snapshot and FIRE_FIELDS.isdisjoint(snapshot),
                    'need the original ID-bound creation receipt')
        saved = original(receipt.get('proposal'), session, now, durability)
        require(args[1:] == [active['id']] and active['cron'] == saved['job']['cron'],
                'original job ID and schedule required')
        check_fire_times((receipt, active), saved['fire_at'], required=args[0] == 'verify')
        if args[0] == 'verify':
            return {**summary, 'action': 'verified', 'fire_at': saved['fire_at']}
        require('CronDelete' in tools, 'need cancel support')
        return {'action': 'delete', 'id': active['id']}
    return summary


if __name__ == '__main__':
    try:
        raw = sys.stdin.buffer.read(65537)
        require(len(raw) <= 65536, 'snapshot too large')
        print(json.dumps(plan(sys.argv[1:], json.loads(raw.decode('utf-8'), object_pairs_hook=unique_object))))
    except (ValueError, RecursionError, OSError) as error:
        # Never reflect job text, arguments, or parser diagnostics into a tool result.
        reason = str(error) if isinstance(error, Refusal) else 'invalid snapshot'
        print(f'keep-warm: {reason}', file=sys.stderr)
        sys.exit(2)
