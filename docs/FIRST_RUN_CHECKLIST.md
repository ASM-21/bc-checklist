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

Interim, written at milestone M1. The refresh and Pages workflows arrive in M3 and add their own checks here.

1. In the first `ci` run, confirm the `node --test` step ran the JavaScript tests in tests/js/ (the log ends with a pass count and `fail 0`), rather than printing that node was not found.
2. Confirm the `make ship-check` step ran (it runs because `template_demo/` is gone) and passed.
3. Nothing in this repo fetches data yet, so a failed first run changes nothing.
