"""Build a profile card from the same public daily counts shown by GitHub."""
from datetime import date, timedelta, timezone, datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen
import re

START = date(2025, 5, 30)
DAY = timedelta(days=1)
SITE = 'https://github.com/users/renit21c/contributions'
OUTPUT = Path(__file__).resolve().parents[1] / 'assets' / 'activity.svg'


class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cells = {}
        self.values = {}
        self.focus = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'td' and attrs.get('data-date'):
            self.cells[attrs['id']] = date.fromisoformat(attrs['data-date'])
        if tag == 'tool-tip':
            self.focus = self.cells.get(attrs.get('for'))

    def handle_data(self, data):
        if self.focus:
            match = re.match(r'(No|[0-9,]+) contributions? on ', data.strip())
            if match:
                n = match.group(1)
                self.values[self.focus] = 0 if n == 'No' else int(n.replace(',', ''))

    def handle_endtag(self, tag):
        if tag == 'tool-tip':
            self.focus = None


def parse(html):
    parser = Calendar()
    parser.feed(html)
    if not parser.values or len(parser.cells) != len(parser.values):
        raise ValueError('Incomplete GitHub contribution calendar')
    return parser.values


def download(url):
    req = Request(url, headers={'User-Agent': 'renit21c-profile', 'Accept-Language': 'en-US'})
    with urlopen(req, timeout=30) as response:
        return parse(response.read().decode())


def calendar(today):
    counts = {}
    for year in range(START.year, today.year):
        counts.update(download(f'{SITE}?from={year}-01-01&to={year}-12-31'))
    counts.update(download(SITE))
    # Never publish a zero or a broken streak when the response is incomplete.
    if any(today - DAY*i not in counts for i in range((today - START).days+1)):
        raise ValueError('Missing dates in GitHub response')
    return counts


def streaks(counts, today):
    best = run = 0
    for day in sorted(counts):
        if day > today:
            break
        # Today is still open, so yesterday's streak survives until midnight.
        if day == today and not counts[day]:
            break
        run = run+1 if counts[day] else 0
        best = max(best, run)
    return run, best


def render(counts, today):
    current, longest = streaks(counts, today)
    total = sum(counts.get(today - i*DAY, 0) for i in range(365))
    text = 'font-family="Arial,Helvetica,sans-serif"'
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 314" width="1120" height="314">',
        f'<title>{total} contributions in 365 days. Current streak {current} days. Best streak {longest} days.</title>',
        '<rect width="1120" height="314" rx="14" fill="#111113"/>',
        f'<g {text} text-anchor="middle">',
    ]
    for x, amount, label in [(192, total, 'Contributions'), (560, current, 'Current streak'), (928, longest, 'Longest streak')]:
        fill = '#ff3446' if x == 560 else '#fafafa'
        unit = '' if x == 192 else (' day' if amount == 1 else ' days')
        svg.append(f'<text x="{x}" y="94" fill="{fill}" font-size="68" font-weight="bold">{amount:,}<tspan font-size="32">{unit}</tspan></text>')
        svg.append(f'<text x="{x}" y="139" fill="#cccbd0" font-size="30">{label}</text>')
    svg += ['</g>', '<path d="M376 48v90 M744 48v90" stroke="#3e3e41" stroke-width="2"/>']
    # 52 weekly bars, oldest first. Each ends on the same weekday as today.
    weeks = [sum(counts.get(today-DAY*(week*7+i), 0) for i in range(7)) for week in reversed(range(52))]
    for i, n in enumerate(weeks):
        height = 6+round(64*(n/max(1,max(weeks)))**.65)
        color = '#e50914' if n else '#36363a'
        svg.append(f'<rect x="{42+i*20}" y="{242-height}" width="15" height="{height}" rx="3" fill="{color}"/>')
    svg.append(f'<text x="42" y="285" {text} fill="#c7c7cd" font-size="24">Past year</text>')
    svg.append(f'<text x="1078" y="285" text-anchor="end" {text} fill="#c7c7cd" font-size="24">{today:%d %b %Y}</text>')
    return '\n'.join(svg+['</svg>', ''])


if __name__ == '__main__':
    today = datetime.now(timezone.utc).date()
    OUTPUT.write_text(render(calendar(today), today), encoding='utf-8')
