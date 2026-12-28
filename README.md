# backfetch-website

The website of Backfetch, an open-source Mac backup app in development. A main page, a page for
privacy and the legal notice, and a page for missing addresses, in plain HTML and CSS.

There is no build step, no JavaScript and no request to another host. Everything that gets
published is in `public/`.

## View it

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory public
```

Then open <http://127.0.0.1:8000>. This simple server does not apply `_headers` and does not show
`404.html` for missing addresses. Open <http://127.0.0.1:8000/404.html> to see that page.

## Notes

- `public/_headers` sets the security headers on Cloudflare. It blocks scripts, inline styles and
  everything from other hosts, so keep styles in `style.css`.
- Every claim about the app must match what has been built and tested. What is planned is called
  planned.
- The illustration on the main page is one drawing for all window sizes. On phones, `style.css` moves
  the cloud above the Mac and the doghouse next to it, and lets the dog run in front of them.
- Its places and times are listed in `style.css`, above the parts that use them. A file changes from one
  drawing to another when the dog takes it and lets go of it. So `--rest`, `--mac`, `--house`, `--place`
  and the poses `--lean` and `--stretch` have to be changed together, for both layouts.
- The dog in it is three drawings: standing, running and turning around. Each takes over from the one before in
  the same pose. The turning one is a row of slices that follow each other, so its body bends, and its paws
  step one after the other. The numbers for it come from the design. They are too many to change by hand.
- After every second file, the dog bumps into the files in the house with its rear. `closer` is the way it turns
  nearer to them, `jolt-1` and `jolt-2` are the files.
- `python3 art/dog-gait.py` checks that the paws of the running dog stay in place on the ground and that its
  leaps fit the way it runs. Run it after a change to the places, the leaps or the angles of the legs.
- The dog is drawn in `index.html`, `privacy.html` and `404.html`, because its mouth has the colour of
  the page behind it. The icons have their own drawings. Change them together.

## Hosting

Cloudflare Workers publishes `public/` after every push to `main`, with the settings in
`wrangler.jsonc`. To try it the way Cloudflare serves it, with `_headers` and `404.html`:

```sh
npx wrangler dev
```

## Small files

- `robots.txt` and `sitemap.xml` are for search engines. Add new pages to the sitemap.
- `.well-known/security.txt` says where to report a security problem. It has to have an end date:
  **renew `Expires` before December 2027**, for at most one year.
- `bimi.svg` is the logo that some mail apps show next to our emails. A DNS record points to it. Keep its
  address, and keep it under 32 KB in the format "SVG Tiny PS".
- `favicon.ico` is for older browsers and for programs that ask for it without reading the page.

## Fonts

Both are in `public/fonts/`, reduced to Latin characters, under the SIL Open Font License. The licence
texts are next to them.

- Fredoka for headings, only in the one weight that is used (600). It was made from the variable font
  in the [Google Fonts repository](https://github.com/google/fonts/tree/main/ofl/fredoka) with
  [fontTools](https://github.com/fonttools/fonttools):

  ```sh
  fonttools varLib.instancer "Fredoka[wdth,wght].ttf" wght=600 wdth=100 -o Fredoka-600.ttf
  pyftsubset Fredoka-600.ttf --flavor=woff2 --layout-features='*' \
    --unicodes=U+0020-007E,U+00A0-00FF,U+0131,U+0152-0153,U+2013-2014,U+2018-201A,U+201C-201E,U+2020-2022,U+2026,U+20AC,U+2122 \
    --output-file=public/fonts/fredoka-semibold.woff2
  ```

- Atkinson Hyperlegible Next for everything else.

## Icons and link preview

`public/favicon.svg` is the simple drawing for small sizes. `art/icon-large.svg` has more detail. The
pictures are made from these two and from `art/social-preview.html`, with `rsvg-convert` (from librsvg)
and Chrome:

```sh
rsvg-convert -w 64 public/favicon.svg -o public/favicon.png
for size in 16 32 48; do rsvg-convert -w $size public/favicon.svg -o /tmp/$size.png; done
python3 art/make-favicon-ico.py public/favicon.ico /tmp/16.png /tmp/32.png /tmp/48.png
rsvg-convert -w 180 art/icon-large.svg -o public/apple-touch-icon.png
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --hide-scrollbars \
  --allow-file-access-from-files --window-size=1200,630 \
  --screenshot=public/social-preview.png art/social-preview.html
```
