# Advocacy

An archive of daily and weekly social-media drafts. GitHub Models writes the
drafts; a small renderer turns each headline into an animated SVG card. Both
the text and the image are committed to this repository and displayed on
GitHub Pages. Nothing is posted to a social network automatically: review
the drafts and download the card before sharing.

## Set up

1. Enable GitHub Actions and GitHub Models for this repository/account. The
   workflow uses the built-in `GITHUB_TOKEN` with `models: read` and
   `contents: write`; repository rules must allow it to push to the default
   branch. Model availability and rate limits depend on your account.
2. In **Settings → Pages**, choose **GitHub Actions** as the source. Permit the
   `github-pages` deployment environment if it has protection rules.
3. Optionally set the repository Actions variable `SOCIAL_TOPIC` to describe
   the subject of your posts. The default is open-source advocacy.
4. Merge this workflow into the default branch. A push deploys the current
   archive. Daily drafts run at 09:00 UTC and weekly drafts on Monday at
   09:15 UTC. Actions schedules can be delayed by GitHub.
5. To generate a draft immediately, run **Social archive** from the Actions
   tab on the default branch and select `daily` or `weekly`. A period that
   already has a draft is skipped. The same run deploys the updated archive,
   because commits made with `GITHUB_TOKEN` do not start a push workflow.

The public Pages URL is shown in the workflow's deployment and in repository
Pages settings. Generated drafts are in `site/posts.json` and cards are in
`site/images/`; they are public if the repository or Pages site is public.
AI output can be inaccurate: review it before sharing.

## Local development

Python 3 is the only runtime requirement. From the repository root, run
`python3 -m unittest discover -s tests` for the focused tests and
`python3 -m http.server --directory site` to preview the archive at
`http://localhost:8000/`. To generate locally, provide a token with
`models: read` as `GITHUB_TOKEN` and run
`python3 scripts/generate.py daily` (or `weekly`). You may set `SOCIAL_TOPIC`
and `GITHUB_MODEL` in the environment. The default model is
`openai/gpt-4.1`.
