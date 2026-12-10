# theodeblic.fr

Static website for Théo de Blic. Plain HTML, no build step on the server.

Deploy: cPanel, Git Version Control, "Update from Remote", then "Deploy HEAD Commit".
`.cpanel.yml` copies `index.html`, `assets/`, `fonts/`, `.htaccess` and `robots.txt` into `~/theodeblic.fr/`.

The page is exported from the Claude design (Main.dc.html), so edit it there and re-export rather than editing `index.html` by hand.
