#!/usr/bin/env python3
"""Build a private, reproducible source index. No skill, hook or plugin is run."""
import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
SHARE = '.config/skillshare/skills'
TARGETS = {'.agents/skills': 'universal', '.claude/skills': 'claude', '.codex/skills': 'codex',
           '.cursor/skills': 'cursor', '.cursor/skills-cursor': 'cursor',
           '.hermes/skills': 'hermes', '.cua-driver/skills': 'cua'}
PLUGINS = tuple(f'.{host}/plugins/{kind}' for host in ('claude', 'codex') for kind in ('cache', 'synced'))
ROOTS = (SHARE, *PLUGINS, *TARGETS)
SUPPORT = ('.config/skillshare/agents', '.claude/hooks', '.claude/agents', '.claude/commands',
           '.codex/hooks', '.codex/agents', '.cursor/hooks', '.cursor/agents')
SKIP = {'.git', '.trash', '.in_use', 'node_modules', '.venv', '__pycache__', '.omc', '.omx', '.hub', '.locks'}
FIXTURE = {'fixture', 'fixtures', 'test', 'tests', '__tests__', 'testdata', 'sandbox', 'examples', 'example'}
PRIVATE = re.compile(r'(^|[./_-])(credentials?|secrets?|\.env|env|private[-_]key|passwords?|keychain)([./_-]|$)', re.I)
# Metadata holdbacks are counted without collecting names, paths, hashes or assets.
HOLD = re.compile(
    r'cryptanaly|crypto[-_](?:attack|break|crack)|discrete[-_]log|factorization|hash[-_](?:crack|collision)|'
    r'ecdlp|(?:rsa|aes|sha256)[-_](?:break|attack|crack)|brute[-_]force|credential[-_]stuff|'
    r'pentest|penetration[-_]test|offensive|red[-_]team|exploit|credential[-_]attack|bounty[-_]hunt|'
    r'malware|phishing|ransomware|osint|owasp[-_]\d+[-_]audit|security[-_]scan|vuln(?:erability)?[-_](?:scan|research|discover)|'
    r'reconnaissance|keylogger|sql[-_]injection|privilege[-_]escalation|reverse[-_]shell|bug[-_]bounty|payload[-_]generation|'
    r'(?:password|wifi)[-_]crack|evasion|stealth|cookie[-_]theft|blocked[-_]page[-_]recovery|'
    r'pathogen|wet[-_]lab|synthetic[-_]bio|biosecurity|bioweapon|virology|protein[-_]design|gene[-_]edit|'
    r'genom|unimol|scientific-pkg-gget|bioprotocol|crispr|bacterial[-_]culture|viral[-_]vector', re.I)
TOPICS = {
    'jira': r'jira', 'django': r'django', 'kotlin': r'kotlin', 'seo': r'seo|search[- ]engine[- ]optimization',
    'healthcare': r'health[- ]?care|hipaa|patient[- ]care|clinical|medical|pubmed|fhir|ehr|emr',
}
TOPICS = {k: re.compile(r'(?<![a-z0-9])(?:' + pattern + r')(?![a-z0-9])', re.I) for k, pattern in TOPICS.items()}
DEDICATED = re.compile(
    r'(?:source-command-)?jira(?:-integration)?|django(?:-celery|-patterns|-security|-tdd|-verification)?|'
    r'kotlin(?:-testing|-patterns|-coroutines-flows|-exposed-patterns|-ktor-patterns)?|'
    r'health-?care(?:-cdss-patterns|-emr(?:-patterns)?|-eval-harness|-phi-compliance)?|'
    r'hipaa(?:-compliance)?|scientific-db-pubmed-database|seo(?:-audit)?')
# A primary routing hypothesis, never evidence of behavioral equivalence. More specific matches first.
ROUTES = {
    'finance': 'financial|finance|fund-operations|billing|investment|investor|banking|trading|amm|payment|x402|capital-markets|three-statement|firefly-iii|evm|valuation|credit|forecast|ramp',
    'security': 'security|secure|hardening|permission|guardrails|safety|safety-guard|gateguard|advisory|guard|careful|freeze|unfreeze',
    'mobile': 'mobile|ios|swift\\w*|react-native|android|flutter|expo|gestures|on-device|compose-multiplatform|liquid-glass',
    'testing': 'tests?|testing|verification|verify|evals?|tdd|e2e|qa|benchmark|regression|prove-it|dogfood|wiremock|canary|visual-verdict',
    'review': 'review|pr|prcheckloop|audit|code-quality|codehealth|critic|critique|blast-radius|change-impact|simplif\\w*|refactor|pony\\w*|judge|slop-code|lint',
    'architecture': 'architecture|architect|system-design|adr|adrs|codebase-design|domain-modeling|statechart|hexagonal|module-governance|contract-first|interface-design|archify|graphify|latency-critical',
    'media': 'video|media|audio\\w*|manim|animation|animate|motion|youtube|illustrat\\w*|svg|ascii|music|songwriting|blender|renderdoc|shader\\w*|gimp|inkscape|obs-studio|shotcut|audacity|kdenlive|live2d|musescore|rekordbox|krita|wavetone|caption\\w*|imagegen|playback|playlists|spotify|logo|b-roll|choreograph|photographic|remotion|3d-cad|freecad|seaclip',
    'design': 'design|figma|ui|ux|taste|pixel|brand|typography|layout\\w*|wireframe|color|moodboard|mockup|prototype|hallmark|glassmorphism|micro-interaction|art-direction|canvas|mascot|sonner|storyb\\w*|dark-mode|light-mode|inspiration|make-interfaces|visualize|diagram|dashboard|visual-explainer|mermaid|drawio',
    'frontend': 'frontend|react|nextjs|angular|vue|vite|nuxt4|accessibility|a11y|web|turbopack|composition-patterns|javascript|webgl|lottie|gsap|sites',
    'data': 'data|database|postgres|mysql|sql|redis|prisma|clickhouse|supabase|queries|airtable|openrefine|chromadb|qgis|spreadsheets|analytics|mybatis|jpa|excel|sheets|bases',
    'infrastructure': 'deployment|deploy|cloud\\w*|docker|kubernetes|terraform|ci|cd|network|cisco|bgp|homelab|ssh|observability|monitoring|gateway|honeycomb|ubicloud|uncloud|vercel|pm2|adguardhome|flox|production|tracing|release|shipping|ship|health',
    'backend': 'backend|api|rest|fastapi|laravel|quarkus|rails|springboot|nestjs|dotnet|tinystruct|bun-runtime|mailtrap|server|nodejs|connector|webhook',
    'ai': 'ai|llm|model[s]?|ml|mle|pytorch|prompt\\w*|inference|training|nlp|recsys|ollama|deepseek|comfyui|minimax|novita|generative|retrieval|deep-learning|ranking|ranker',
    'research': 'research\\w*|search|scrap\\w*|arxiv|literature|scientific|prediction|predict|competitive|competitor|citation\\w*|scholar|exa|zotero|intelwatch|notebooklm|news|documentation-lookup|openai-docs|external-context|hackernews',
    'writing': 'writing|write|writer|docs|documentation|prose|humanizer|copywriting|article|content|slides|presentations|pdf|documents?|changelog|memo|announcement|unslop|simplified-english|translate|template|localization|i18n|letterhead|crosspost|markdown|wiki',
    'product': 'product|spec|planning|plan|interview|brainstorming|idea|grill\\w*|rfc|epic|tickets|story|blueprint|proposal|discovery|requirements|scope|lens|roadmap|office-hours|ceo|onboarding|intent|questionnaire|triage',
    'business': 'business|sales|marketing|distribution|campaign|logistics|legal|procurement|inventory|agreement|enterprise|client|pricing|counterparty|trade|quality-nonconformance|carrier|outreach|lead|billing|company|freelance|strategy|customer|linkedin|social|esign|job|demand|market|supplier',
    'productivity': 'productivity|notes|calendar|meeting|reminders|email|imessage|messages|mail|obsidian|google|office|slack|inbox|page[s]?|space|schedule\\w*|planning|weekly|adhd|handoff|work-pets|pets?|status|chief-of-staff|travel|flight|rental|train|activities|library|maps|siyuan|joplin|libreoffice|calibre|zoom|himalaya|garden|action-items',
    'automation': 'automation|automate|hook\\w*|workflow\\w*|browser|desktop|computer-use|cua|macrocli|n8n|loop|repl|notifications|notifier|session|auto-update|monitor|shell|continuous|schedule|safari|iterm2|terminal',
    'agents': 'agent\\w*|skill\\w*|orchestrat\\w*|harness|superpowers|autopilot|ralph\\w*|codex|claude|omc|ecc|team|council|memory|context|token|mcp|paperclip|mempalace|100x|autonomous|self-improve|instinct|learn|task|devfleet|orch|dev-team|prompt|hermes|gstack|operator|subagent|recall|remember|reasonix|teamwork|fleet|manager|execute|executing|cost|compact|ctx|plugin|reflect|parallel|coach',
    'build': 'build|bug\\w*|debug\\w*|fix|typescript|golang|python|rust|coding|code|implementation|implement|programming|development|engineering|git|github|worktrees|branch|migration|migrate|java|cpp|perl|error|game|godot|conventions|devex|setup|scaffold|performance|optimization|improve|port|modernize|quality|debt|software|merge|delivery|legacy|commit|sdd|typescript|repo|stacked|go|refine|inspection|feature|spike',
    'tools': 'cli|tools?|terminal|doctor|install\\w*|settings|config\\w*|statusline|upgrade|extensions?|sdk|integrations?|utilities|editor|lldb|diagnos\\w*|nslogger|hud|commands?',
}
MATCHERS = {k: re.compile(r'(?:^|-)(?:' + rule + r')(?:$|-)') for k, rule in ROUTES.items()}


def domain(name, origin):
    if 'taste-skill' in origin.lower():
        return ('writing' if name == 'taste-copywriting' else 'design'), 'collection'
    if '_gstack' in origin:
        for key, names in {
            'agents': {'captain', 'write-skill'},
            'testing': {'digital-twin'},
            'review': {'autoplan', 'retro', 'deslop-shared-libs'},
            'design': {'design-review', 'plan-design-review', 'design-motion'},
            'writing': {'document-release'},
            'product': {'plan-ceo-review'},
            'infrastructure': {'landing-report'},
        }.items():
            if name in names:
                return key, 'collection'
    # Compound intents override generic words like "review", "design" or "search".
    overrides = {
        'frontend': 'animate-ui',
        'security': 'access configure',
        'finance': 'ito-baskets',
        'backend': 'api-design',
        'review': 'split-to-prs santa-method health',
        'automation': 'browse keep-warm',
        'business': 'inventory-demand-planning production-scheduling motion-pricing creative-brief project-flow-ops connections-optimizer xurl',
        'infrastructure': 'nasiko-control-plane platform-factory ito-compute',
        'research': 'scientific-thinking-literature-review',
        'design': 'baoyu-infographic skin-designer minimalist-skill',
        'media': 'p5js now-playing browse-collections videodb improve-animations remove-animations cli-anything-videocaptioner',
        'agents': 'write-skill writing-skills ck growth-log openclaw-persona-forge rules-distill recursive-decision-ledger create-rule',
        'build': 'writing-plans project-guidelines-example brownfield-retrospective opensource-pipeline git-workflow git-workflow-and-versioning',
        'product': 'goal whats-next onboard',
        'productivity': 'findmy rename-chat plan-my-day email-inbox-triage weekly-review-planning productivity-review knowledge-ops',
        'writing': 'taste-copywriting simplified-english antislop antislop-human caveman templates doc-maintenance release-announcement release-changelog',
        'tools': 'origin share',
    }
    for key, phrases in overrides.items():
        if name in phrases.split():
            return key, 'name'
    if name.endswith(('-flight-search', '-rental-search')) or name in ('activities-search', 'train-search', 'flight-search'):
        return 'productivity', 'name'
    if 'investment-banking' in origin:
        return 'finance', 'collection'
    if '_iart-ai-' in origin and name not in {'motion-pricing', 'client-revisions', 'creative-brief'}:
        return 'media', 'collection'
    if name.startswith('cisco-ios'):
        return 'infrastructure', 'name'
    for key, pattern in MATCHERS.items():
        if pattern.search(name.replace('_', '-')):
            return key, 'name'
    for marker, key in [('emilkowalski', 'design'), ('oh-my-claudecode', 'agents'),
                        ('_paperclip', 'agents'), ('_gstack', 'build'), ('_mattpocock', 'build')]:
        if marker in origin:
            return key, 'collection'
    return 'tools', 'unresolved'


def skillshare_state():
    """Consume only global path/disabled flags. Missing or malformed status is not enabled."""
    try:
        proc = subprocess.run(['skillshare', 'list', '-g', '--json'], check=True, timeout=40,
                              stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL)
        entries = json.loads(proc.stdout)
        if isinstance(entries, list):
            return {item['relPath']: item.get('disabled') is True for item in entries
                    if isinstance(item, dict) and isinstance(item.get('relPath'), str)}
    except (OSError, subprocess.SubprocessError, ValueError):
        pass
    return None


def _read_descriptor(home, root, parts):
    """Pin each directory and check the open leaf, never a separate pathname."""
    if root not in ROOTS or not parts or any(part in ('', '.', '..') or '/' in part for part in parts):
        raise ValueError('Invalid discovery path')
    limit = 4 * 1024 * 1024
    directory = os.O_RDONLY | os.O_NOFOLLOW | os.O_DIRECTORY
    fd = os.open(home, directory)
    try:
        for part in (*root.split('/'), *parts):
            child = os.open(part, directory, dir_fd=fd)
            os.close(fd)
            fd = child
        leaf = os.open('SKILL.md', os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
    finally:
        os.close(fd)
    try:
        info = os.fstat(leaf)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > limit:
            raise ValueError('Not a standalone bounded descriptor')
        with os.fdopen(leaf, 'rb', closefd=False) as source:
            data = source.read(limit + 1)
        if len(data) != info.st_size or os.fstat(leaf).st_nlink != 1:
            raise ValueError('Descriptor changed during scan')
        return data
    finally:
        os.close(leaf)


def redacted(path):
    # An earlier classification (e.g. fixture) must not make a held path publishable.
    return bool(PRIVATE.search(path) or HOLD.search(path))


def origin_for(root, parts):
    if root in SUPPORT:
        return root
    size = 3 if root.endswith('/cache') else 2 if root.endswith('/synced') else 1
    if root == '.claude/skills' and parts[:1] == ('synced',):
        size = 3
    return '/'.join((root, *parts[:size]))


def excluded(root, parts):
    parts = tuple(part.lower() for part in parts)
    tokens = set(parts)
    if tokens & FIXTURE:
        return 'fixture'
    # Legacy install names stay here so existing copies on disk are still classed as own source.
    if tokens & {'_chrisbull', 'chrisbull-skills', 'skill-suggest', 'projects-task-router',
                 'one-at-a-time-questions', 'bullsos-control', 'mega-pack'}:
        return 'own-source'
    if any(re.match(r'^_?(?:context7|firecrawl|rea|leanrea|reverse-engineer-anything)(?:$|[-_])', p) for p in tokens):
        return 'excluded-source'
    if (tokens & {'anthropic', 'anthropic-skills', 'claude-plugins-official'}
            or (root == '.claude/plugins/cache' and len(parts) >= 2 and parts[1] in {
                'claude-md-management', 'feature-dev', 'frontend-design', 'ralph-loop', 'typescript-lsp'})
            or (root == '.claude/plugins/synced' and 'skill-creator' in tokens)
            or (root == '.claude/skills' and parts[:1] == ('synced',) and tokens & {
                'android-widget-builder', 'iphone-widget-builder', 'chrome-browser', 'computer-use',
                'built-in-browser', 'deep-research', 'xlsx', 'docx', 'pptx', 'pdf', 'google-workspace', 'docs'})):
        return 'native-source'
    joined = '/'.join(parts)
    if HOLD.search(joined):
        return 'metadata-hold'
    if PRIVATE.search(joined):
        return 'private'
    # Dedicated topics only. Ambiguous compounds and children of a mixed
    # collection stay reviewable, with a scope flag, rather than disappearing.
    for part in parts:
        name = part.lstrip('_').replace('_', '-')
        for key, pattern in TOPICS.items():
            if pattern.search(name) and DEDICATED.fullmatch(name):
                return 'topic-' + key
    return None


def variant(parts):
    if 'docs' in parts and 'skills' in parts and parts.index('docs') < parts.index('skills'):
        return 'translation'
    if set(parts) & {'.agents', '.kiro', '.cursor', 'pi', 'migrated-command-skills', 'agent-harness'}:
        return 'adapter'
    if set(parts) & {'in-progress', 'deprecated', 'vendor', 'skills-releases', 'optional', 'bundled'}:
        return 'embedded'
    return 'primary'


def classify(parts, filename):
    name = filename.lower()
    folders = set(parts)
    for key in ['hook', 'reference', 'template', 'command', 'agent', 'script', 'asset']:
        if key + 's' in folders or name == key + 's.json':
            return key
    if name.startswith(('license', 'copying', 'notice')):
        return 'license'
    if name in ('plugin.json', 'marketplace.json', 'mcp.json', '.mcp.json'):
        return 'manifest'
    if name.endswith(('.js', '.ts', '.cjs', '.mjs', '.py', '.sh', '.rb', '.ps1', '.zsh', '.bash')):
        return 'code'
    return 'support'


def discover(home):
    """Walk once without following symlinks. Only register links into surveyed roots."""
    candidates, links, packages = [], [], {}
    roots, gaps = {}, Counter()
    by_origin = defaultdict(list)
    blocked = {}
    for root in (*ROOTS, *SUPPORT):
        base = home / root
        if not base.is_dir():
            roots[root] = 'absent'
            continue
        if base.resolve() != base:
            roots[root] = 'symlink-skipped'
            continue
        roots[root] = 'surveyed'
        def error(_):
            gaps['walk-error'] += 1
        for folder, dirs, files in os.walk(base, onerror=error):
            parent = Path(folder)
            parts = parent.relative_to(base).parts
            keep = []
            for sub in sorted(dirs):
                if sub in SKIP:
                    continue
                entry = parent / sub
                if entry.is_symlink():
                    if root in TARGETS and not parts:
                        try:
                            dest = entry.resolve(strict=True)
                            if dest.is_relative_to(home) and dest.relative_to(home).as_posix().startswith(tuple(r + '/' for r in ROOTS)):
                                links.append((entry.relative_to(home).as_posix(), dest.relative_to(home).as_posix(), TARGETS[root]))
                            else:
                                gaps['outside-target-link'] += 1
                        except (RuntimeError, OSError):
                            gaps['broken-link'] += 1
                    else:
                        gaps['directory-link-skipped'] += 1
                else:
                    keep.append(sub)
            dirs[:] = keep
            if not parts and root not in SUPPORT:
                continue
            if root in PLUGINS and len(parts) < (3 if root.endswith('/cache') else 2):
                continue
            origin = origin_for(root, parts)
            reason = excluded(root, parts)
            # Anonymous app IDs hide the provider. Only apply this to a single remote app,
            # never to a mixed collection with a similarly named member.
            if root in PLUGINS and root.endswith('/cache') and parts[1].startswith('app-') and len(parts) == 4 and parts[-1] == 'skills':
                if set(dirs) & {'firecrawl', 'firecrawl-deep-research', 'context7', 'reverse-engineer-anything'}:
                    blocked[origin] = 'excluded-source'
            if root == '.claude/plugins/synced' and len(parts) == 3 and parts[-1] == 'skills':
                if set(dirs) in ({'skill-creator'}, {'one-at-a-time-questions'}):
                    blocked[origin] = 'native-source' if 'skill-creator' in dirs else 'own-source'
            if origin in blocked:
                reason = blocked[origin]
            if root in ROOTS and 'SKILL.md' in files:
                candidates.append((root, parts, origin, reason))
            if reason:
                continue
            if origin not in packages:
                packages[origin] = {'origin': origin, 'version': parts[2] if root.endswith('/cache') else None,
                                    'kind': 'plugin' if root in PLUGINS else 'support' if root in SUPPORT else 'collection',
                                    'assets': Counter(), 'descriptors': 0, 'licenses': [], 'entrypoints': []}
            pack = packages[origin]
            if root in ROOTS and 'SKILL.md' in files:
                pack['descriptors'] += 1
            for filename in sorted(files):
                if filename == 'SKILL.md' or filename.startswith('.') and filename != '.mcp.json' or PRIVATE.search(filename):
                    continue
                if HOLD.search(filename) or any(p.search(filename) for p in TOPICS.values()):
                    continue
                path = parent / filename
                if path.is_symlink() or not path.is_file():
                    continue
                relative = path.relative_to(home / origin)
                kind = classify(relative.parts[:-1] if root not in SUPPORT else (root.split('/')[-1],), filename)
                if kind in ('hook', 'agent', 'command', 'script') and (
                        filename == 'hooks.json' or relative.parts[0] in {'hooks', 'agents', 'commands', 'scripts'}
                        or root in SUPPORT):
                    pack['entrypoints'].append(relative.as_posix())
                if kind == 'license':
                    pack['licenses'].append(relative.as_posix())
                try:
                    size = path.stat().st_size
                except OSError:
                    gaps['stat-error'] += 1
                    continue
                pack['assets'][kind] += 1
                # Metadata only: no executable, reference, attachment or config content read.
                by_origin[origin].append(f'{relative}\0{size}\n')
    for origin in blocked:
        packages.pop(origin, None)
    for origin, pack in packages.items():
        pack['metadata_sha256'] = sha256(''.join(by_origin[origin]).encode()).hexdigest()
    # Root descriptors and alphabetically earlier siblings can precede the marker.
    candidates = [(root, parts, origin, blocked.get(origin, reason))
                  for root, parts, origin, reason in candidates]
    return candidates, links, packages, roots, gaps


def source_name(parts):
    if parts[-1] == 'skills' and 'cli_anything' in parts:
        return 'cli-anything-' + parts[-2].replace('_', '-').lower()
    return parts[-1].lstrip('_').lower()


def coverage(rows):
    out = io.StringIO()
    writer = csv.writer(out, lineterminator='\n')
    writer.writerow(['source_id', 'destination', 'basis', 'mixed', 'parity', 'migration'])
    for row in rows:
        destination = 'needs-routing' if row['basis'] == 'unresolved' else 'megapack-' + row['domain']
        writer.writerow([row['id'], destination, row['basis'], '|'.join(row['mixed']), 'unverified', 'retain'])
    return out.getvalue()


# Presence indicators, not an assertion that a dependency is required or installed.
SIGNALS = {
    'mcp': re.compile(rb'\bmcp\b|mcp__', re.I),
    'network': re.compile(rb'https?://|\b(?:curl|wget)\b', re.I),
    'shell': re.compile(rb'```(?:bash|sh|zsh)|\b(?:shell|bash)\b', re.I),
    'package-manager': re.compile(rb'\b(?:pipx?|npm|npx|bunx|pnpm|brew|uvx|yarn)\b', re.I),
    'python': re.compile(rb'\bpython3?\b', re.I),
    'node': re.compile(rb'\bnode(?:js)?\b', re.I),
}


def sections(text):
    """Return only one-based line intervals. Headings inside fenced examples are not tasks."""
    lines = text.splitlines()
    start = 1
    if lines and lines[0].strip() == '---':
        end = next((n for n, line in enumerate(lines[1:120], 2) if line.strip() == '---'), None)
        if end:
            start = end + 1
    ranges, fence = [], None
    for number, line in enumerate(lines[start-1:], start):
        marker = re.match(r'^ {0,3}(`{3,}|~{3,})', line)
        if marker:
            if fence is None:
                fence = marker[1]
            elif marker[1].startswith(fence) and line.strip() == marker[1]:
                fence = None
            continue
        if not fence and re.match(r'^ {0,3}#{1,3}\s+', line) and number > start:
            if any(x.strip() for x in lines[start-1:number-1]):
                ranges.append((start, number-1))
            start = number
    if any(x.strip() for x in lines[start-1:]):
        ranges.append((start, len(lines)))
    return ranges or [(1, max(1, len(lines)))]


def scan(home, state):
    home = home.resolve()
    candidates, links, packages, roots, gaps = discover(home)
    exposed = defaultdict(set)
    for _, destination, target in links:
        exposed[destination].add(target)
    groups = defaultdict(list)
    anchors = {}
    exclusions, variants, ignored_links = Counter(), Counter(), Counter()
    skipped, seen, registries = [], set(), set()
    for root, parts, origin, reason in candidates:
        folder = '/'.join(parts)
        relative = root + '/' + folder + '/SKILL.md'
        if root == SHARE:
            registries.add(folder)
        if not reason:
            try:
                body = _read_descriptor(home, root, parts)
            except (OSError, RuntimeError, ValueError):
                reason = 'unreadable-or-linked'
        if reason:
            exclusions[reason] += 1
            if not redacted(relative):
                skipped.append({'path': relative, 'reason': reason})
            continue
        name = source_name(parts)
        digest = sha256(body).hexdigest()
        targets = sorted(exposed[relative[:-len('/SKILL.md')]])
        disabled = root == SHARE and (state or {}).get(folder, False)
        status = 'conflict' if disabled and targets else 'disabled' if disabled else 'linked' if targets else 'unknown'
        record = {'path': relative, 'name': name, 'origin': origin, 'variant': variant(parts),
                  'state': status, 'targets': targets}
        variants[record['variant']] += 1
        seen.add(relative[:-len('/SKILL.md')])
        if not groups[digest]:
            text = body.decode('utf-8', 'replace')
            anchors[digest] = sections(text)
            mixed = sorted(topic for topic, pattern in TOPICS.items() if pattern.search(text))
            front = re.match(r'\A---[ \t]*\r?\n(.*?)^---[ \t]*\r?$', text[:8192], re.S | re.M)
            meta = front.group(1) if front else ''
            metrics = {'mixed': mixed, 'bytes': len(body),
                       'signals': sorted(k for k, pattern in SIGNALS.items() if pattern.search(body)),
                       'declares_hooks': bool(re.search(r'^hooks\s*:', meta, re.M)),
                       'declares_tools': bool(re.search(r'^(?:allowed-tools|tools)\s*:', meta, re.M))}
        else:
            metrics = groups[digest][0][1]
        groups[digest].append((record, metrics))
    # Preserve per-copy activation, origin and asset evidence even for byte-identical skills.
    rows, copies, ids = [], [], {}
    for digest, matches in groups.items():
        entries = [m[0] for m in matches]
        ordered = sorted(entries, key=lambda r: (r['variant'] != 'primary',
                                                 not r['path'].startswith(SHARE + '/'), len(r['path']), r['path']))
        first = ordered[0]
        source_id = 'src-' + sha256(first['path'].encode()).hexdigest()[:20]
        primary, basis = domain(first['name'], first['origin'])
        statuses = {item['state'] for item in entries}
        if 'conflict' in statuses or ('disabled' in statuses and len(statuses) > 1):
            status = 'conflict'
        elif 'disabled' in statuses:
            status = 'disabled'
        else:
            status = 'linked' if 'linked' in statuses else 'unknown'
        mixed = set(matches[0][1]['mixed'])
        mixed.update(key for key, pattern in TOPICS.items() if any(pattern.search(e['path']) for e in entries))
        rows.append({**first, **matches[0][1], 'mixed': sorted(mixed), 'id': source_id, 'domain': primary, 'basis': basis,
                     'sha256': digest, 'state': status, 'targets': sorted({t for r in entries for t in r['targets']})})
        for item in entries:
            ids[item['path'][:-len('/SKILL.md')]] = source_id
        if len(entries) > 1:
            copies.append({'id': source_id, 'copies': ordered})
    rows.sort(key=lambda row: row['id'])
    link_records = []
    for path, destination, target in links:
        if destination in seen:
            link_records.append({'path': None if redacted(path) else path, 'target': target, 'id': ids[destination]})
        else:
            ignored_links[target] += 1
    queue = io.StringIO()
    writer = csv.writer(queue, lineterminator='\n')
    writer.writerow(['source_id', 'first_line', 'last_line', 'status'])
    for row in rows:
        status = 'scope-review' if row['mixed'] else 'unverified'
        for start, end in anchors[row['sha256']]:
            writer.writerow([row['id'], start, end, status])
    counts = Counter(row['name'] for row in rows)
    assets = Counter()
    for pack in packages.values():
        assets.update(pack['assets'])
    plugins = [p for p in packages.values() if p['kind'] == 'plugin']
    unmatched = set(state or {}) - registries
    registry_only = Counter(excluded(SHARE, Path(item).parts) or 'unresolved' for item in unmatched)
    registry = None if state is None else {'listed': len(state), 'disabled': sum(state.values()),
                                           'registry_only': registry_only}
    baseline = {'schema': 1, 'roots': roots, 'gaps': gaps, 'skillshare': registry,
                'observed': len(candidates), 'excluded': exclusions, 'variants': variants,
                'distinct': len(rows), 'duplicates': sum(len(g)-1 for g in groups.values()),
                'links': len(link_records), 'other_links': ignored_links, 'overlapping_names': sum(n > 1 for n in counts.values()),
                'states': Counter(r['state'] for r in rows), 'domains': Counter(r['domain'] for r in rows),
                'signals': Counter(k for r in rows for k in r['signals']),
                'mixed': sum(bool(r['mixed']) for r in rows), 'unresolved': sum(r['basis'] == 'unresolved' for r in rows),
                'descriptor_bytes': sum(r['bytes'] for r in rows), 'plugin_packages': len(plugins),
                'plugin_only': sum(not p['descriptors'] for p in plugins), 'assets': assets,
                'review_ranges': sum(map(len, anchors.values())), 'verified_parity': 0, 'safe_to_disable': 0, 'startup_ms': None, 'routing_accuracy': None}
    return {'sources.json': rows, 'coverage.csv': coverage(rows), 'review.csv': queue.getvalue(), 'baseline.json': baseline,
            'aliases.json': {'links': link_records, 'duplicates': sorted(copies, key=lambda c: c['id'])},
            'exclusions.json': {'counts': exclusions, 'entries': skipped}, 'packages.json': list(packages.values()),
            'attribution.json': [{'origin': p['origin'], 'version': p['version'], 'license_files': p['licenses'],
                                  'reuse': 'not-cleared'} for p in packages.values()],
            'migration.json': {'retain': [r['id'] for r in rows], 'safe_to_disable': [], 'plugins': 'retain',
                               'blocked_by': ['unverified-parity', 'unverified-rights', 'unverified-dependencies']}}


def encoded(result):
    for name, value in result.items():
        yield name, (value if isinstance(value, str) else json.dumps(value, sort_keys=True, ensure_ascii=True, indent=2) + '\n').encode()


def changed(directory, result):
    return [name for name, data in encoded(result) if not (directory / name).is_file()
            or (directory / name).is_symlink() or (directory / name).read_bytes() != data]


def save(directory, result):
    for name, data in encoded(result):
        with tempfile.NamedTemporaryFile(dir=directory, prefix='.scan-', delete=False) as out:
            try:
                out.write(data)
                out.close()
                os.replace(out.name, directory / name)
            finally:
                Path(out.name).unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--write', action='store_true', help='replace the private snapshots beside this script')
    mode.add_argument('--check', action='store_true', help='read only; exit 1 on drift or missing snapshots')
    parser.add_argument('--no-skillshare', action='store_true', help='skip disabled-state lookup; absence is unknown')
    args = parser.parse_args()
    result = scan(Path.home(), None if args.no_skillshare else skillshare_state())
    if args.check:
        diff = changed(HERE, result)
        print('Changed: ' + ', '.join(diff) if diff else 'No inventory drift detected')
        return int(bool(diff))
    if args.write:
        if not result['sources.json'] or result['baseline.json']['gaps'].get('walk-error'):
            parser.error('Incomplete scan; refusing to replace snapshots')
        save(HERE, result)
    print(json.dumps(result['baseline.json'], indent=2, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
