# Portfolio CSS build

The published pages use local, precompiled Tailwind 3.4 CSS instead of the development-only Play CDN.

Run the following from this directory after changing utility classes in `index.html`, `about.html`, or `calisma-profili.html`:

```sh
npm ci
npm run build
```

Commit the regenerated `assets/tailwind.min.css`. If adding Material Symbols icon names, regenerate the local fonts as well:

```sh
# Requires Python 3, fonttools and brotli.
npm run build:fonts
```

The icon font includes only names used by these pages. Fonts are provided under their respective licenses in `assets`.
