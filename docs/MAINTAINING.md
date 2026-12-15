# Maintaining

How the shared machinery from bc-template works, and how to keep it working with almost no effort. The sections up to "Removing the template demo" come from the template and stay true in every repo. The last section covers this repo's own code and checks.

## Make targets

| Target | What it does |
|---|---|
| `make verify` | `lint`, `test`, schema validation, data dictionary check, claims check, console examples, site offline check, social preview check. Must pass from a fresh clone. |
| `make lint` | `ruff check .` with the settings in pyproject.toml. |
| `make test` | `pytest`, then `node --test`. If node is missing it is skipped with a note, unless JavaScript tests exist, in which case it fails. |
| `make claims` | Rewrites every claim marker from its producer, then lists numbers outside claim markers (warnings only). |
| `make examples` | Runs every `console example` block in README.md and docs/. |
| `make dictionary` | Regenerates docs/DATA_DICTIONARY.md from the schemas. |
| `make social-preview` | Regenerates .github/social-preview.png from project.json. |
| `make ship-check` | The final gate. Fails on the untouched template by design. |

Python runs through `uv run --frozen`, so every command uses the versions pinned in uv.lock. `make verify PY=python3` uses another interpreter that already has the packages.

## Claims and caveats

A number in README.md or docs/ that comes from an output sits inside a claim marker, written as `<!-- claim:some-id -->42<!-- /claim -->`. A producer in `claims/*.py` returns the text, through a module-level `CLAIMS: dict[str, Callable[[], str]]`. `make claims` rewrites the markers; `make verify` fails, showing the expected and the found text, when a marker is stale. Markers inside code spans and code blocks are treated as examples and ignored, and docs/inputs/ is never scanned.

A caveat paragraph starts with `<!-- caveat:some-id -->`. Every ID in caveats.txt must appear exactly once in README.md or docs/, so deleting a caveat fails the build.

`python tools/claims.py --lint-numbers` lists numbers outside claim markers. It ignores versions, years, section and step numbers, numbered list items, headings, URLs and console examples. Treat each line it prints as a question: should this number come from an output?

## Console examples

A fenced block with the info string `console example` is run by `make examples`. Lines starting with `$ ` are commands, run through the shell from the repo root with a timeout (60 seconds unless `timeout=N` is given). The lines after a command are its expected output, stdout and stderr together. A line that is exactly `...` matches any number of lines. Every command must exit 0, except that `exit=N` in the info string sets the expected exit code of the last command in the block.

Example commands must not modify tracked files. In a git checkout the runner compares the working tree before and after and fails if a tracked file changed. Write scratch output to a temporary or ignored location.

## Schemas and the data dictionary

Every output has a JSON Schema (Draft 2020-12) in `schemas/` with a `schema_version` property. `schemas/MAP.yml` maps glob patterns of data files to schemas; `tools/validate_schemas.py` checks JSON, JSONL and YAML files and prints the file, the path inside it and the rule broken.

Every property needs `description`, `x-unit` (a string, or null when there is no unit) and `examples`. `tools/data_dictionary.py` writes docs/DATA_DICTIONARY.md from the schemas and lists every field that lacks one of these. `make verify` fails if the committed dictionary is stale; run `make dictionary` and commit.

## Outputs, fetching and failures

- Write outputs with `tools/stable_json.py` (`write_if_changed`, `write_jsonl_if_changed`). Keys are sorted, the format is fixed, and a file is only rewritten when its bytes change, so a workflow can commit only when output changed.
- Fetch with `tools/polite_http.py`. Create one `PoliteClient` per run. It sends a User-Agent with the repo URL, uses ETag and Last-Modified with a cache in `.cache/http/`, retries only network errors and 5xx with capped exponential backoff, stops at once on 403 or 429, and refuses a second fetch of the same URL in one run. `BC_OFFLINE=1` serves fixtures only.
- When a pipeline gate fails, keep the last good output and call `tools/gh_issue.py` with a stable failure key. It keeps exactly one issue per key, found by a hidden marker in the issue body: it updates the open one, reopens the newest closed one, or creates one. The workflow job needs `permissions: issues: write` and `GITHUB_TOKEN` in its environment. `--dry-run` makes no network calls.

## Static site

If the repo has a `site/` folder, `tools/site_offline_check.py` fails on any load from another origin in HTML, SVG, CSS or JS. Plain `<a href>` links are allowed. Namespace URIs that browsers never fetch go in tools/site_offline_allow.txt. Vendor third-party files into `site/` instead, and record their licence in NOTICE.

## Social preview

`make social-preview` draws the 1280x640 image from `repo_name`, `description` and `repo_url` in project.json, with flat shapes and Pillow's embedded Aileron font (licence in NOTICE). `make verify` fails when the committed image no longer matches project.json. Upload the image in the repo settings by hand; it is listed in docs/LAUNCH_CHECKLIST.md.

## Scheduled workflows and the keepalive

The rule, from the GitHub documentation source (repository github/docs at commit 497671ebee089b38c8dc13ee9d09422405556ef3, read through raw.githubusercontent.com on 2026-10-19):

- data/reusables/actions/scheduled-workflows-disabled.md: "In a public repository, scheduled workflows are automatically disabled when no repository activity has occurred in 60 days."
- content/actions/reference/workflows-and-actions/events-that-trigger-workflows.md, section `schedule`: scheduled workflows run only on the default branch, with `GITHUB_SHA` the last commit on the default branch and `GITHUB_REF` the default branch. The same page says a deactivated scheduled workflow is reactivated when a user with write permission commits a change to its `cron` schedule.
- data/reusables/actions/schedule-delay.md: scheduled runs can be delayed at busy times, including the start of every hour, so the cron minute here is 17.
- content/actions/how-tos/manage-workflow-runs/disable-and-enable-workflows.md: how to re-enable a disabled workflow by hand (Actions tab, or `gh workflow enable`).

`.github/workflows/keepalive.yml` runs weekly. `tools/keepalive.py` checks the committer date of the newest commit and, only if it is more than 45 days old, rewrites `.github/keepalive.txt` and commits it as `github-actions[bot]`; the workflow then pushes. With a weekly run the commit lands between day 45 and day 52, before day 60. Do not change it to commit daily. Not stated in the pages above, and so unverified: that a push made with the workflow's GITHUB_TOKEN counts as "repository activity". This is in docs/FIRST_RUN_CHECKLIST.md.

## CI and when ship-check runs

`.github/workflows/ci.yml` runs `make verify` on every push and pull request. Its last step runs `make ship-check` only when the folder `template_demo/` does not exist. The step is a shell test (`if [ -d template_demo ]`), so the template and a repo still in M1 stay green, and from the moment M1 deletes the demo every push is held to the ship rules. Checkout uses `fetch-depth: 0` because ship-check reads every commit author.

## What ship-check enforces

Settings live in tools/ship_check.toml; change them only with a line in docs/DECISIONS.md.

- Placeholder words and leftover skeleton markers in any text file, except CLAUDE.md, docs/SPEC.md, tools/ship_check.py and tests/tools/. The word list is in tools/ship_check.py.
- Template leftovers: `template_demo/`, any other path with template_demo in its name, TEMPLATE_README.md, project.json still naming the template, and CITATION.cff whose title or repository-code does not match project.json.
- Em dashes and en dashes in docs: Markdown, text, CFF and HTML files, NOTICE and the issue forms.
- Image, audio, video and archive files, except `.github/social-preview.png`.
- Data files over 256 KB outside folders named fixtures, samples or data.
- Loads from other origins in `site/`.
- Secret patterns (GitHub, AWS, Slack and Google keys, private keys, long quoted values assigned to names like api_key or password).
- Commit authors other than the noreply address in CLAUDE.md section 1 and the GitHub Actions bot.
- Workflow lines marked `# SHA UNVERIFIED`.

## Pinned actions

Each third-party action is pinned to a full commit SHA with the tag in a comment. They were checked on 2026-10-19 with `git ls-remote --tags` against the action's own repository (each tag is a lightweight tag that points straight at the commit), and the action.yml at each SHA was read to confirm the inputs used.

| Action | Tag | Commit |
|---|---|---|
| actions/checkout | v7.0.1 | 3d3c42e5aac5ba805825da76410c181273ba90b1 |
| actions/setup-python | v7.0.0 | 5fda3b95a4ea91299a34e894583c3862153e4b97 |
| astral-sh/setup-uv | v10.3.0 | 1c37ad07a6a961277cf70c0d37d6f313000f5884 |
| actions/configure-pages | v6.0.0 | 45bfe0192ca1faeb007ade9deae92b16b8254a0d |
| actions/upload-pages-artifact | v5.0.0 | fc324d3547104276b827a68afc52ff2a11cc49c9 |
| actions/deploy-pages | v5.0.1 | 368f82528645a54fb793d4d04e342629a3f51346 |

The last three (used by the `pages` workflow) were checked the same way on 2026-10-23.

To update one: run `git ls-remote --tags https://github.com/OWNER/ACTION`, take the commit for the new tag (for an annotated tag, the line ending in `^{}`), read its action.yml, and change the SHA and the comment together. If a SHA cannot be checked, mark the line `# SHA UNVERIFIED` and add it to docs/FIRST_RUN_CHECKLIST.md; ship-check will refuse to pass until it is checked.

## Dependencies and the lockfile

The lockfile is uv.lock, made with uv 0.11.32; CI installs the same uv version. The tools' packages are in the `tools` dependency group and pytest and ruff in `dev`; a tool's own runtime dependencies go in `[project] dependencies`. `exclude-newer` in pyproject.toml makes uv ignore releases newer than a fixed date, so a lock never picks up a package released days earlier. To refresh: move that date to about two weeks before today, run `uv lock --upgrade`, run `make verify`, and commit pyproject.toml and uv.lock together.

## Removing the template demo

In M1, once the repo has its first real schema, output, claim and console example, delete all of these, then run `make dictionary` and `make verify`:

- the folder `template_demo/`
- `schemas/template_demo_output.schema.json` and its line in `schemas/MAP.yml`
- `claims/template_demo.py`
- `docs/TEMPLATE_DEMO.md` and the `template-demo-synthetic` line in caveats.txt

`make verify` names anything left behind (a MAP.yml line pointing at a deleted schema, a caveat ID with no marker), and `make ship-check` names any leftover file.

## This repo's pipelines

### refresh (weekly, Monday 06:41 UTC, and by hand)

- Fetches: one GitHub API request for bc-dataset's releases (`https://api.github.com/repos/ASM-21/bc-dataset/releases`), then, only if needed, the release zips. Untagged snapshots are never fetched.
- Acts only when every region in `site/data/units.json` has a published release tagged `<region>-<version>` with the asset `bc-dataset-<tag>.zip`, and at least one tag is new. Otherwise it logs `waiting` or `up-to-date` and changes nothing.
- Gates (src/refresh/build_units.py): the asset's sha256 digest when the API gives one; each table's SHA-256 and row count against bc-dataset's `_versions`; region and version on every row; unique unit IDs; every form and name belongs to a listed unit; form counts; mapped columns exist; game version never goes down; at most 2% of a region's units disappear; the result passes `validate_units`. The same zips then refresh docs/inputs/bc-dataset/ (the first 20 rows of every table, `_versions`, DATA_DICTIONARY.md and PROVENANCE.json; src/refresh/inputs_copy.py), so the tests check the new list against its own releases. Then `src.site_version --write`, `tools/claims.py --write` and `make verify` run before the pull request is opened.
- Output: a pull request from the branch `refresh/bc-dataset` titled "Update unit list to bc-dataset <tags>". Merge it after checking the counts (docs/FIRST_RUN_CHECKLIST.md item 0). Saved profiles adapt on their own: removed units are archived, never deleted, and ticked forms a unit no longer has stay saved and are named on screen (tests/js/saves.test.js tests this with a save made on an older list).
- Failure keys: `refresh:fetch` (API or download), `refresh:gate` (a gate failed), `refresh:source` (a zip is not a bc-dataset release), `refresh:verify` (`make verify` failed after a rebuild). One issue per key (tools/gh_issue.py).
- When bc-dataset publishes the Cat Guide flag or rarity names: set the column in `src/refresh/field_map.json` (and nothing else), run the refresh, and the app shows the Cat Guide setting and rarity names through `field_status`. Then update docs/ACCURACY.md and close Q13 or Q14.
- To rerun by hand: Actions tab, `refresh`, "Run workflow". To build locally from release zips: `python -m src.refresh.build_units --source <zip> ... --tag <tag> ... --retrieved-utc <time>` (see `--help`).

### pages (on push to `main` touching `site/`, and by hand)

- Checks `validate_units`, `site_version --check` and `site_offline_check`, then publishes `site/` to GitHub Pages. If a check fails, nothing is published and the last site stays.
- Needs Pages set to "GitHub Actions" in the repo settings.

### The site

- `site/index.html`, `site/app.css`, `site/app/*.js` (ES modules, no build step), `site/sw.js`, `site/manifest.webmanifest`, `site/icon.svg`, `site/data/units.json` and `site/data/PROVENANCE.json`.
- After any change in `site/`, run `python -m src.site_version --write` so the service worker's VERSION changes; tests fail otherwise. A new file in `site/` must also be added to `FILES` in `site/sw.js`.
- To try it locally, serve the folder: `python -m http.server --directory site` and open the address it prints. The README has a runnable example.
- Schema changes: bump the schema's `schema_version` default, update `site/app/contract.js` (tests/js/contract.test.js compares the two), add a migration step in `site/app/migrate.js` for the profile backup, and add a test that the step loses nothing.

### Checks and helpers

- `python -m src.refresh.validate_units`: the unit-list gate (schema, order, canonical JSON, provenance hashes).
- `python -m src.refresh.golden`: compares the human observations in `tests/golden/` with the unit list.
- `fixtures/`: synthetic test files (`python tests/make_synthetic_fixtures.py`) and real cut-down bc-dataset tables in `fixtures/bc-dataset/` (`python tests/make_real_fixtures.py <release zips>`).
- JavaScript tests run with Node's built-in runner (`node --test`), no packages. `package.json` sets `"type": "module"` so the app's modules load in Node unchanged.
