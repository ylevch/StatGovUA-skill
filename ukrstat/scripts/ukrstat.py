#!/usr/bin/env python3
"""Read-only Ukrstat SDMX discovery and retrieval. Python 3.10+, standard library."""
import argparse
import csv
import hashlib
import json
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, quote
from urllib.request import Request, urlopen

BASE = 'https://stat.gov.ua/sdmx/workspaces/default:integration/registry/sdmx/3.0'


def dump(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding='utf-8')


def ref(value):
    m = re.search(r'=([^:]+):([^()]+)\(([^)]+)\)(?:\.(.+))?$', str(value))
    if not m:
        raise ValueError(f'Unsupported SDMX reference: {value!r}')
    return m.groups()


def label(obj, lang='en'):
    names = obj.get('names', {})
    return names.get(lang) or names.get('uk') or names.get('en') or obj.get('name') or obj.get('id', '')


class Client:
    def __init__(self, cache, refresh=False):
        self.cache = Path(cache)
        self.refresh = refresh
        self.requests = []

    def get(self, path, params=None, cache=True):
        url = BASE + '/' + path + ('?' + urlencode(params) if params else '')
        key = hashlib.sha256(url.encode()).hexdigest()
        file = self.cache / (key + '.json')
        if cache and not self.refresh and file.exists() and time.time() - file.stat().st_mtime < 86400:
            saved = json.loads(file.read_text(encoding='utf-8'))
            self.requests.append({**saved['request'], 'cache_hit': True})
            return saved['body']
        for attempt in range(3):
            try:
                with urlopen(Request(url, headers={'Accept': 'application/json', 'User-Agent': 'ukrstat-skill/1.0'}), timeout=90) as r:
                    raw = r.read()
                    info = {'url': url, 'status': r.status, 'content_type': r.headers.get('Content-Type'),
                            'retrieved_at': datetime.now(timezone.utc).isoformat(), 'sha256': hashlib.sha256(raw).hexdigest()}
                body = json.loads(raw) if raw else {'data': {'dataSets': [], 'structures': []}}
                if body.get('errors'):
                    raise ValueError(f'SDMX error: {body["errors"]}')
                self.requests.append(info)
                if cache:
                    dump(file, {'request': info, 'body': body})
                return body
            except HTTPError as e:
                if e.code not in (429, 500, 502, 503, 504) or attempt == 2:
                    raise RuntimeError(f'HTTP {e.code}: {url}\n{e.read(1000).decode("utf-8", errors="replace")}') from e
                time.sleep(min(int(e.headers.get('Retry-After', '2')) if e.headers.get('Retry-After', '2').isdigit() else 2, 30))
            except (URLError, TimeoutError):
                if attempt == 2:
                    raise
                time.sleep(2 ** attempt)

    def structure(self, kind, agency='all', ident='all', version='latest', references='none'):
        return self.get('/'.join(['structure', kind, quote(agency, safe=''), quote(ident, safe=''), quote(version, safe='+~')]),
                        {'detail': 'full', 'references': references})['data']

    def flows(self):
        return self.structure('dataflow').get('dataflows', [])

    def flow(self, ident, agency='SSSU', version=None):
        found = [f for f in self.flows() if f['id'] == ident and f['agencyID'] == agency]
        if version:
            found = self.structure('dataflow', agency, ident, version).get('dataflows', [])
        if len(found) != 1:
            raise ValueError(f'Expected one dataflow for {agency}:{ident}; found {len(found)}')
        return found[0]

    def metadata(self, flow):
        a, i, v, _ = ref(flow['structure'])
        data = self.structure('datastructure', a, i, v, 'descendants')
        candidates = [s for s in data['dataStructures'] if s['agencyID'] == a and s['id'] == i]
        if len(candidates) != 1:
            raise ValueError('DSD reference did not resolve uniquely')
        return data, candidates[0]


def resolve(data, urn, collection):
    a, i, v, item = ref(urn)
    matches = [x for x in data.get(collection, []) if x['agencyID'] == a and x['id'] == i
               and (x['version'] == v or '+' in v or '~' in v)]
    if len(matches) != 1:
        raise ValueError(f'Unresolved or ambiguous {urn}; fetch this reference explicitly')
    obj = matches[0]
    if item:
        obj = next(x for x in obj['concepts'] if x['id'] == item)
    return obj


def components(data, dsd):
    c = dsd['dataStructureComponents']
    dims = c['dimensionList']
    groups = [('dimension', sorted(dims.get('dimensions', []), key=lambda x: x['position'])),
              ('time', dims.get('timeDimensions', [])), ('attribute', c.get('attributeList', {}).get('attributes', [])),
              ('measure', c.get('measureList', {}).get('measures', []))]
    out = []
    for kind, items in groups:
        for item in items:
            concept = resolve(data, item['conceptIdentity'], 'conceptSchemes')
            # A local representation overrides the inherited concept representation.
            representation = item.get('localRepresentation', concept.get('coreRepresentation', {}))
            enum = representation.get('enumeration')
            codes = resolve(data, enum, 'codelists').get('codes', []) if enum else []
            out.append({**item, 'kind': kind, 'names': concept.get('names', {}), 'enumeration': enum, 'codes': codes})
    return out


def decode_value(desc, value):
    if value is None:
        return None
    if desc.get('values') is not None and isinstance(value, int):
        v = desc['values'][value]
        return v.get('id', v.get('value', v.get('name')))
    # Non-enumerated SDMX 2.0 attributes are inline arrays (including multilingual text).
    return value[0] if isinstance(value, list) and len(value) == 1 else value


def decode(message):
    """Flatten SDMX-JSON 2.0; keep dataset/series/observation attributes and nulls."""
    data = message['data']
    structures = data.get('structures', [])
    if not isinstance(structures, list):
        raise ValueError('Expected SDMX-JSON 2.0 structures array; retain raw response')
    rows = []
    for number, ds in enumerate(data.get('dataSets', [])):
        if ds.get('action', 'Replace') != 'Replace':
            raise ValueError('Delta/history actions require separate handling')
        st = structures[ds.get('structure', 0)]
        dims, attrs = st.get('dimensions', {}), st.get('attributes', {})
        measures = st.get('measures', {}).get('observation', [{'id': 'OBS_VALUE'}])
        def dim_values(level, key):
            defs = dims.get(level, [])
            indices = str(key).split(':') if defs else []
            if len(indices) != len(defs):
                raise ValueError(f'Dimension count mismatch at {level}: {key}')
            return {d['id']: decode_value(d, int(idx)) for d, idx in zip(defs, indices)}
        def attributes(level, values):
            defs = attrs.get(level, [])
            if len(values) > len(defs):
                raise ValueError(f'Unknown attributes at {level}')
            return {d['id']: decode_value(d, values[i] if i < len(values) else None) for i, d in enumerate(defs)}
        base = {'DATASET_INDEX': number, **dim_values('dataSet', ':'.join(map(str, ds.get('dimensions', [])))),
                **attributes('dataSet', ds.get('attributes', []))}
        series = ds.get('series', {})
        if ds.get('observations') is not None:
            series = {'': {'observations': ds['observations']}}
        for key, ser in series.items():
            common = {**base, **dim_values('series', key), **attributes('series', ser.get('attributes', []))}
            for obs_key, values in ser.get('observations', {}).items():
                n = len(measures)
                row = {**common, **dim_values('observation', obs_key)}
                row.update({m['id']: values[i] if i < len(values) else None for i, m in enumerate(measures)})
                row.update(attributes('observation', values[n:]))
                rows.append(row)
    return rows


def enrich(rows, comps):
    for c in comps:
        lookup = {x['id']: x for x in c['codes']}
        for row in rows:
            value = row.get(c['id'])
            if isinstance(value, (str, int, float)) and str(value) in lookup:
                code = lookup[str(value)]
                for lang in ('en', 'uk'):
                    row[c['id'] + '_LABEL_' + lang.upper()] = label(code, lang)
    return rows


def filters(args, comps):
    known = {c['id']: c for c in comps}
    params = {}
    for text in args.select:
        k, sep, v = text.partition('=')
        if not sep or k not in known or not v:
            raise ValueError(f'Invalid component selection: {text}')
        if k == 'TIME_PERIOD':
            raise ValueError('Use --start/--end ISO dates for TIME_PERIOD')
        if f'c[{k}]' in params:
            raise ValueError(f'Duplicate selection: {k}; use comma-separated values')
        allowed = {x['id'] for x in known[k]['codes']}
        if allowed and any(x not in allowed for x in v.split(',')):
            raise ValueError(f'Unknown code in {text}; inspect codes first')
        params[f'c[{k}]'] = v
    bounds = []
    for op, date in [('ge', args.start), ('le', args.end)]:
        if date:
            datetime.strptime(date, '%Y-%m-%d')
            bounds.append(op + ':' + date)
    if args.start and args.end and args.start > args.end:
        raise ValueError('--start must be <= --end')
    if bounds:
        params['c[TIME_PERIOD]'] = '+'.join(bounds)
    return params


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cache', default='.ukrstat-cache')
    p.add_argument('--refresh', action='store_true', help='Bypass 24-hour metadata cache')
    sub = p.add_subparsers(dest='command', required=True)
    cat = sub.add_parser('catalogue'); cat.add_argument('terms', nargs='*'); cat.add_argument('--out')
    topics = sub.add_parser('topics'); topics.add_argument('--out', required=True)
    for name in ['inspect', 'codes', 'availability', 'fetch']:
        q = sub.add_parser(name)
        q.add_argument('flow'); q.add_argument('--agency', default='SSSU'); q.add_argument('--version')
        if name == 'codes':
            q.add_argument('component'); q.add_argument('--search', default='')
        if name in ['availability', 'fetch']:
            q.add_argument('--select', action='append', default=[], metavar='DIM=CODE[,CODE]')
            q.add_argument('--start'); q.add_argument('--end')
        if name == 'fetch':
            q.add_argument('--last', type=int); q.add_argument('--out', required=True, help='New output directory')
        else:
            q.add_argument('--out')
    args = p.parse_args()
    client = Client(args.cache, args.refresh)
    if args.command == 'catalogue':
        terms = [t.casefold() for t in args.terms]
        result = [f for f in client.flows() if not terms or any(t in json.dumps(f, ensure_ascii=False).casefold() for t in terms)]
    elif args.command == 'topics':
        result = {'categorySchemes': client.structure('categoryscheme').get('categorySchemes', []),
                  'categorisations': client.structure('categorisation').get('categorisations', [])}
    else:
        flow = client.flow(args.flow, args.agency, args.version)
        metadata, dsd = client.metadata(flow)
        comps = components(metadata, dsd)
        if args.command == 'inspect':
            result = {'flow': flow, 'dsd': {k: dsd[k] for k in ['agencyID', 'id', 'version']},
                      'components': [{k: v for k, v in c.items() if k != 'codes'} | {'code_count': len(c['codes'])} for c in comps]}
        elif args.command == 'codes':
            c = next((c for c in comps if c['id'] == args.component), None)
            if c is None:
                raise ValueError(f'Unknown component: {args.component}')
            result = [x for x in c['codes'] if args.search.casefold() in json.dumps(x, ensure_ascii=False).casefold()]
        else:
            params = filters(args, comps)
            path = f"{args.command if args.command == 'availability' else 'data'}/dataflow/{flow['agencyID']}/{flow['id']}/{flow['version']}/*"
            if args.command == 'availability':
                result = client.get(path + '/*', params, cache=False)
            else:
                out = Path(args.out)
                if out.exists():
                    raise ValueError('Output directory already exists; choose a new directory')
                if args.last is not None:
                    if args.last < 1:
                        raise ValueError('--last must be positive')
                    params['lastNObservations'] = args.last
                params['dimensionAtObservation'] = 'TIME_PERIOD'
                raw = client.get(path, params, cache=False)
                # Save source before decoding so unsupported response shapes remain recoverable.
                dump(out / 'raw.json', raw)
                dump(out / 'structure.json', metadata)
                dump(out / 'flow.json', flow)
                dump(out / 'requests.json', client.requests)
                rows = enrich(decode(raw), comps)
                for row in rows:
                    row.update({'FLOW_AGENCY': flow['agencyID'], 'FLOW_ID': flow['id'], 'FLOW_VERSION': flow['version']})
                    for selected, value in params.items():
                        if selected.startswith('c[') and selected != 'c[TIME_PERIOD]':
                            component = selected[2:-1]
                            if str(row.get(component)) not in value.split(','):
                                raise ValueError(f'Server did not respect {selected}={value}; inspect raw response')
                    period = str(row.get('TIME_PERIOD', ''))
                    if re.fullmatch(r'\d{4}', period):
                        if (args.start and period < args.start[:4]) or (args.end and period > args.end[:4]):
                            raise ValueError('Server returned periods outside requested year bounds; inspect raw response')
                dump(out / 'data.json', rows)
                columns = list(dict.fromkeys(k for row in rows for k in row))
                with (out / 'data.csv').open('w', encoding='utf-8-sig', newline='') as f:
                    if columns:
                        writer = csv.DictWriter(f, fieldnames=columns); writer.writeheader()
                        writer.writerows({k: json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else v for k, v in row.items()} for row in rows)
                result = {'rows': len(rows), 'series': len({tuple(str(row.get(c['id'])) for c in comps if c['kind'] == 'dimension') for row in rows}),
                          'periods': sorted({str(row.get('TIME_PERIOD')) for row in rows}),
                          'null_values': sum(row.get('OBS_VALUE') is None for row in rows), 'output': str(out.resolve()),
                          'selection': params, 'flow': flow, 'dsd_version': dsd['version'], 'requests': client.requests}
                dump(out / 'manifest.json', result)
                print(json.dumps({k: result[k] for k in ['rows', 'series', 'periods', 'null_values', 'output']}, ensure_ascii=False, indent=2))
                if not rows:
                    print('No observations for this query; this does not establish that the topic is absent.', file=sys.stderr)
                    return 2
                return 0
    if args.out:
        dump(args.out, result)
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (ValueError, RuntimeError, URLError, KeyError, IndexError, StopIteration) as exc:
        print(f'Error: {exc}', file=sys.stderr)
        sys.exit(1)
