"""Plan one session-local cache ping from a host snapshot. No I/O beyond stdin/stdout."""
import hashlib
import json
import os
import re
import sys
import time


LABEL = '[mega-pack:keep-warm'
ON = ['on', '--allow-one-turn']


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


def proposal(session):
    now = time.time()
    due = time.localtime(now + 40 * 60)
    # The host can run one-shots at :00 and :30 early. Avoid ambiguous local times too.
    if due.tm_min in (0, 30):
        due = time.localtime(now + 41 * 60)
    require(time.localtime(now - 3600).tm_isdst == due.tm_isdst == time.localtime(now + 7200).tm_isdst,
            'near a clock change; cannot verify one-shot timing')
    cron = f'{due.tm_min} {due.tm_hour} {due.tm_mday} {due.tm_mon} *'
    return {'action': 'create', 'job': {'cron': cron, 'prompt': ping(session, cron),
                                        'recurring': False, 'durable': False}}


def plan(args, snapshot):
    require(args in (['status'], ON, ['off']) or (len(args) == 2 and args[0] == 'off'),
            'expected status, on --allow-one-turn, or off [receipt]')
    session = os.environ.get('CLAUDE_CODE_SESSION_ID', '')
    require(re.fullmatch(r'[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}', session)
            and isinstance(snapshot, dict) and snapshot.get('session_id') == session,
            'missing or mismatched current session')
    tools, jobs = snapshot.get('tools'), snapshot.get('jobs')
    require(isinstance(tools, list) and 'CronList' in tools and isinstance(jobs, list),
            'need a complete current-session CronList snapshot')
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
        if not prompt.strip().lower().startswith((LABEL, '[keep-warm')):
            continue
        cron = job.get('cron')
        require(active is None and isinstance(cron, str) and re.fullmatch(r'[0-9]{1,2}( [0-9]{1,2}){3} \*', cron)
                and job.get('recurring') is False and job.get('durable') is False
                and prompt == ping(session, cron), 'ambiguous, legacy or unverified keep-warm job')
        active = {'action': 'active', 'id': job['id'], 'cron': cron}

    if not active:
        return proposal(session) if args == ON else {'action': 'inactive'}
    if args[0] == 'off':
        require('CronDelete' in tools and args[1:] == [active['id']], 'need cancel support and original job ID')
        return {'action': 'delete', 'id': active['id']}
    return active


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
