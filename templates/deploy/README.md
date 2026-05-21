# Deploy script templates

Parameterized starting points, not part of the importable package. Copy into a new
project's `scripts/` and adjust. They encode a small, cheap deploy topology that
works well pre-scale:

- **`deploy-web.ps1`** — build a static marketing site + a SPA, merge the SPA under a
  subpath, deploy the merged tree to a Cloudflare Pages project. Run from the repo root:
  ```powershell
  .\deploy-web.ps1 -ProjectName my-web -SiteDir landing -AppDir app -AppSubpath app
  ```
- **`deploy-api-fly.ps1`** — deploy a containerized API to Fly.io with the remote
  builder (no local Docker). Pair with autoscale-to-zero in `fly.toml`:
  ```powershell
  .\deploy-api-fly.ps1 -App my-api
  ```

Operational notes worth remembering:
- `fly secrets set KEY=value --app <app>` triggers a rolling redeploy of the existing
  image — no rebuild needed.
- For a single Pages project serving both a site and a SPA, ship a `_redirects` file in
  the site's `public/` that rewrites SPA routes to the SPA's `index.html`.
