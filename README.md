# theodeblic.fr

Static website for Théo de Blic. Plain HTML, no build step on the server.

Deploy: cPanel, Git Version Control, "Update from Remote", then "Deploy HEAD Commit".
`.cpanel.yml` copies `index.html`, `assets/`, `fonts/`, `.htaccess` and `robots.txt` into `~/john.theodeblic.fr/` (test site; change to `~/theodeblic.fr/` for go-live).

The page is exported from the Claude design (Main.dc.html), so edit it there and re-export rather than editing `index.html` by hand.

## Rebuilding index.html from the Claude page

The page is edited in Claude (a Design artifact, `Main.dc.html`). To turn it into these files:

1. Save the artifact's `project/Main.dc.html` locally.
2. `python3 -I tools/build_static.py Main.dc.html assets /tmp/out fonts` (builds one combined page)
3. `python3 -I tools/build_pages.py /tmp/out` (splits it into the real pages: `/`, `/results/`, `/coaching/`, `/gallery/` and the French `/fr/`, `/fr/resultats/`, `/fr/coaching/`, `/fr/galerie/`, and writes `sitemap.xml`)
4. Copy `/tmp/out/index.html`, `results/`, `coaching/`, `gallery/`, `fr/` and `sitemap.xml` into the repo, and any new files from `/tmp/out/assets/` into `assets/`.
5. Commit and push, then use Update from Remote and Deploy HEAD Commit in cPanel Git Version Control.

`send.php` and `.cpanel.yml` are edited here directly. The contact address is not in this repo: it lives in a private file on the server (`~/.theodeblic-mail.php`).
