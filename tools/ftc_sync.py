"""Pull Iconic 21868 results from FTCScout into data/ftc.json.

Runs daily from GitHub Actions. Uses only the Python standard library.
FTCScout API docs https://ftcscout.org/api
"""
import json, pathlib, time, urllib.request, datetime

TEAM = 21868
FIRST_SEASON = 2022
API = 'https://api.ftcscout.org/rest/v1'
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'data' / 'ftc.json'


def get(path, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(API + path, headers={'User-Agent': 'iconic21868-site-sync'})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except Exception as e:
            if i == tries - 1:
                raise
            time.sleep(2 + i * 3)


def current_season(today):
    # FTC seasons kick off in September and are named by their starting year
    return today.year if today.month >= 9 else today.year - 1


def main():
    today = datetime.date.today()
    data = {'team': TEAM, 'generatedAt': datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).strftime('%Y-%m-%dT%H:%M:%SZ'), 'seasons': []}
    team = get(f'/teams/{TEAM}')
    data['sponsors'] = team.get('sponsors') or []
    data['rookieYear'] = team.get('rookieYear')
    for season in range(current_season(today), FIRST_SEASON - 1, -1):
        events = get(f'/teams/{TEAM}/events/{season}') or []
        awards = get(f'/teams/{TEAM}/awards?season={season}') or []
        out_events = []
        for te in events:
            code = te['eventCode']
            info = get(f'/events/{season}/{code}') or {}
            st = te.get('stats') or {}
            ev = {
                'code': code,
                'name': info.get('name') or code,
                'type': info.get('type'),
                'start': info.get('start'),
                'end': info.get('end'),
                'venue': info.get('venue'),
                'city': info.get('city'),
                'rank': st.get('rank'),
                'wins': st.get('wins'), 'losses': st.get('losses'), 'ties': st.get('ties'),
                'played': st.get('qualMatchesPlayed') or 0,
                'avgNp': (st.get('avg') or {}).get('totalPointsNp'),
                'awards': [{'type': a.get('type'), 'placement': a.get('placement')} for a in awards if a.get('eventCode') == code],
                'matches': [],
            }
            if ev['played'] and season == current_season(today):
                for m in get(f'/events/{season}/{code}/matches') or []:
                    me = next((t for t in m.get('teams', []) if t.get('teamNumber') == TEAM), None)
                    sc = m.get('scores') or {}
                    if not me or not m.get('hasBeenPlayed') or 'red' not in sc:
                        continue
                    ours = sc['red'] if me['alliance'] == 'Red' else sc['blue']
                    theirs = sc['blue'] if me['alliance'] == 'Red' else sc['red']
                    ev['matches'].append({
                        'id': m['id'], 'level': m.get('tournamentLevel'), 'series': m.get('series'),
                        'auto': ours.get('autoPoints'), 'teleop': ours.get('dcPoints'),
                        'total': ours.get('totalPoints'), 'opp': theirs.get('totalPoints'),
                    })
                ev['matches'].sort(key=lambda x: (x['level'] != 'Quals', x['id']))
            out_events.append(ev)
        out_events.sort(key=lambda e: e.get('start') or '', reverse=True)
        data['seasons'].append({'season': season, 'events': out_events})
    OUT.parent.mkdir(exist_ok=True)
    new = json.dumps(data, indent=1, sort_keys=False)
    old = OUT.read_text() if OUT.exists() else ''
    # Only rewrite when results actually changed, so the daily job does not commit noise
    strip = lambda s: '\n'.join(l for l in s.splitlines() if '"generatedAt"' not in l)
    if strip(new) != strip(old):
        OUT.write_text(new)
        print('updated', OUT)
    else:
        print('no changes')


if __name__ == '__main__':
    main()
