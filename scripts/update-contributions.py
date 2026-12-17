"""Render the public GitHub contribution calendar as a local SVG."""

import argparse
from datetime import date, timedelta
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen

COLORS = ("#282430", "#49346f", "#7651aa", "#a78bfa", "#d6bbff")
ROOT = Path(__file__).resolve().parents[1]


class ContributionCalendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.days = {}
        self.heading = ""
        self.in_heading = False

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if attributes.get("id") == "js-contribution-activity-description":
            self.in_heading = True
        if tag == "td" and "data-date" in attributes and "data-level" in attributes:
            day = date.fromisoformat(attributes["data-date"])
            self.days[day] = int(attributes["data-level"])

    def handle_data(self, data):
        if self.in_heading:
            self.heading += data

    def handle_endtag(self, tag):
        if tag == "h2":
            self.in_heading = False


def render(calendar):
    days = sorted(calendar.days)
    if len(days) < 350 or not calendar.heading.strip():
        raise ValueError("GitHub did not return a complete contribution calendar")
    start = days[0] - timedelta(days=(days[0].weekday() + 1) % 7)
    heading = escape(" ".join(calendar.heading.split()))
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="920" height="235" viewBox="0 0 920 235" role="img">',
        f'<title>{heading}</title>',
        '<rect x="1" y="1" width="918" height="233" rx="16" fill="#151319" stroke="#38313f"/>',
        f'<text x="24" y="34" font-family="Arial, sans-serif" font-size="18" font-weight="bold" fill="#e4e0eb">{heading}</text>',
    ]
    for day in days:
        offset = (day - start).days
        week, weekday = divmod(offset, 7)
        x = 24 + week * 16
        y = 75 + weekday * 16
        color = COLORS[calendar.days[day]]
        parts.append(f'<rect x="{x}" y="{y}" width="12" height="12" rx="3" fill="{color}"><title>{day.isoformat()}</title></rect>')
        if day.day <= 7 and weekday == 0:
            parts.append(f'<text x="{x}" y="63" font-family="Arial, sans-serif" font-size="11" fill="#bcb5c8">{day.strftime("%b")}</text>')
    parts.append('<text x="24" y="213" font-family="Arial, sans-serif" font-size="11" fill="#bcb5c8">Public GitHub contribution calendar</text>')
    parts.append('<text x="767" y="213" font-family="Arial, sans-serif" font-size="11" fill="#bcb5c8">Less</text>')
    for index, color in enumerate(COLORS):
        parts.append(f'<rect x="{796 + index * 15}" y="203" width="12" height="12" rx="3" fill="{color}"/>')
    parts.append('<text x="875" y="213" font-family="Arial, sans-serif" font-size="11" fill="#bcb5c8">More</text>')
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--html", type=Path, help="Use a saved GitHub contribution calendar")
    args = parser.parse_args()
    if args.html:
        html = args.html.read_text()
    else:
        request = Request("https://github.com/users/solon-exe/contributions", headers={"User-Agent": "solon-exe-profile"})
        with urlopen(request, timeout=30) as response:
            html = response.read().decode("utf-8")
    calendar = ContributionCalendar()
    calendar.feed(html)
    (ROOT / "assets" / "contributions.svg").write_text(render(calendar))


if __name__ == "__main__":
    main()
