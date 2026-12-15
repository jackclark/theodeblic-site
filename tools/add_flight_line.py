"""Preview only: add the flight line (assets/flight-line.css/.js/.json) to the home pages.

Run from the repo root after build_pages.py output has been copied in:
    python3 -I tools/add_flight_line.py index.html fr/index.html
Safe to run twice.
"""
import sys

TAG = ('<link rel="stylesheet" href="/assets/flight-line.css?v=1">\n'
       '<script src="/assets/flight-line.js?v=1" defer></script>\n')

for path in sys.argv[1:]:
    html = open(path, encoding='utf-8').read()
    if 'flight-line.js' in html:
        print('already has it:', path)
        continue
    assert html.count('</head>') == 1, path
    html = html.replace('</head>', TAG + '</head>')
    open(path, 'w', encoding='utf-8').write(html)
    print('added:', path)
