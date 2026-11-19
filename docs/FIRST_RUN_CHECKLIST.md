# First run checklist

What a human checks after the first real run in GitHub Actions (CLAUDE.md A10). The first part comes from the template and applies to every repo. The second part is this repo's own.

## From the template

1. CI: open the Actions tab after the first push and confirm the `ci` workflow ran `make verify` and passed. Assumed, not verified from this sandbox: that the ubuntu-latest runner image provides `make` and `node`. If `make` is missing the job fails at once; if `node` is missing, `make test` skips JavaScript tests with a note, or fails if the repo has JavaScript tests.
2. Action pins: the three action SHAs in docs/MAINTAINING.md were checked with `git ls-remote` on 2026-10-19. Confirm each step in the first run log shows the same commit. No line is marked `# SHA UNVERIFIED`.
3. Keepalive: run the `keepalive` workflow once by hand (Actions tab, "Run workflow", default branch). On an active repo it should print "keepalive: not needed" and make no commit.
4. Keepalive assumption, unverified: the GitHub docs read on 2026-10-19 say scheduled workflows are disabled after 60 days without "repository activity", but do not say whether a push made with the workflow's GITHUB_TOKEN counts. Once the repo has been quiet for about 50 days, check in the Actions tab that a keepalive commit appeared and that scheduled workflows are still enabled. If they were disabled, re-enable them by hand and record it in docs/DECISIONS.md.
5. Keepalive push permission: the first time the keepalive commits, confirm the push succeeded. If branch protection blocks the bot, allow it or switch the job to open a pull request instead.
6. Issue forms: confirm "Report a wrong value" appears under New issue and blank issues are offered only to maintainers. Create the label `wrong-value` in the repo, since an issue form does not create missing labels.
7. Failure issues: the first time a pipeline gate fails, confirm exactly one issue was opened for its failure key, and that a second failure updated that issue instead of opening another.
8. Social preview: upload `.github/social-preview.png` in the repo settings and check it in a link preview.

## This repo

0. **Launch blocker: replace the snapshot with a tagged bc-dataset release.** The committed `site/data/units.json` is an unpublished bc-dataset snapshot (`dataset_tag` is null, `dataset_commit` is f48d1eb15a9b31b4af2dedf1e703b78dd962b180). Andrew's decision 2 says units come only from a tagged release. Once bc-dataset publishes tagged releases for en, jp, kr and tw (tags such as `en-15.6.1`, asset `bc-dataset-en-15.6.1.zip`), run the `refresh` workflow by hand. It should open a pull request "Update unit list to bc-dataset en-...,jp-...,kr-...,tw-...". Before merging, check in the pull request: the unit and form counts per region in the README table equal the release's `_versions` rows, `dataset_commit` is null and `dataset_tag` lists four tags, the `note` in site/data/PROVENANCE.json ends with the BCData credit, and the CI run on the pull request passed. Also recopy bc-dataset's inputs into docs/inputs/bc-dataset/ from the same release, so the status cells that `make claims` reads from its registry match (audit d10). Until this is done, the site must not be announced.
1. In the first `ci` run, confirm the `node --test` step ran the JavaScript tests in tests/js/ (the log ends with a pass count and `fail 0`), and that the pytest step did not skip tests/test_site.py's JavaScript export checks for lack of node.
2. Confirm the `make ship-check` step ran (it runs because `template_demo/` is gone) and passed.
3. Pages: in the repo settings, under Pages, set the source to "GitHub Actions". Run the `pages` workflow by hand. Its log shows the `page_url`. Open it on a phone and do docs/HUMAN_VERIFICATION.md steps 1 and 2. Check the page's footer shows the same data version as the README "Data status" line.
4. Pages action pins: actions/configure-pages v6.0.0 (45bfe019...), actions/upload-pages-artifact v5.0.0 (fc324d35...) and actions/deploy-pages v5.0.1 (368f8252...) were checked with `git ls-remote --tags` and their action.yml read on 2026-10-23. Confirm the run log shows the same commits.
5. Refresh permissions: the `refresh` workflow opens pull requests with the workflow token. In the repo settings, under Actions, General, turn on "Allow GitHub Actions to create and approve pull requests". Assumed, not verified here: that the runner provides the `gh` command, which the workflow uses for the pull request.
6. Refresh before releases exist: run the `refresh` workflow by hand now. While bc-dataset has no tagged release for every region, it should log `check_release: waiting` and change nothing. If it fails to reach the GitHub API, it opens one issue with the key `refresh:fetch` and changes nothing.
7. A failed first run changes nothing: every gate runs before any file is written, and a failed pull request step leaves the default branch as it was.
