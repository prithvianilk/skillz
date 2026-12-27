---
name: raise-pr
description: Create a GitHub pull request from the current changes, embed Codeviz diagrams for source changes, and trigger a Codex review when the user asks to raise or open a PR.
---

# Raise PR

Raise a pull request for the current repository changes and request a Codex review.

## Workflow

1. Inspect `git status`, the current branch, the diff, and repository guidance. Confirm the changes are coherent and identify the intended base branch; do not include unrelated user changes.
2. Run the repository's relevant formatter, linter, and tests when practical. Report failures and do not claim the PR is ready if required checks fail.
3. Ensure the current branch has a suitable name and commit the requested changes only if they are not already committed. Never create a commit if the user asked only for a draft or explicitly said not to commit.
4. Push the branch to its remote. Before doing so, verify the remote and branch target; do not force-push.
5. Prepare the Codeviz section using the rules below. Create the PR with a concise summary, testing notes, and the rendered Codeviz SVGs when required. Preserve the user's requested draft/ready state. Verify the published PR and its Codeviz section before requesting review.
6. Request a Codex review on the created PR by posting `@codex review`. Report whether the request was posted successfully.
7. Return the PR URL, base/head branches, check status, and whether the Codex review was requested.

## Codeviz in the PR body

- Resolve the target base and exact pushed head as full commit SHAs. Use the PR comparison merge base and head to inspect the complete PR diff, including both paths of renames and the old paths of deletions.
- Invoke the `codeviz` skill only if the diff includes repository source code. Use repository guidance and layout to identify implementation files, including executable source and code-defined migrations outside `src/`. A diff limited to tests, docs, configuration, assets, generated output, or dependency metadata does not qualify. Mixed PRs qualify when they include implementation changes.
- Pass Codeviz the full comparison merge-base and head SHAs and request its GitHub PR output. Keep the rendered SVGs locally until publication is verified. Use those same files for any local preview.
- Put a `## Codeviz` section between `<!-- codeviz:start -->` and `<!-- codeviz:end -->`. Record `<!-- base: FULL_MERGE_BASE_SHA head: FULL_HEAD_SHA -->` on its own line, followed by one Markdown image per SVG in the same order as the verifier arguments. Use the exact local file paths in the image links so GitHub CLI can replace them in place. Keep the section limited to its heading, metadata, and images.
- For SVG publication, use [GitHub CLI 2.99.0](https://github.com/cli/cli/releases/tag/v2.99.0). Confirm the version with `gh --version` before uploading. If the available CLI differs, use the pinned release for this step from a temporary directory, leaving the system installation in place.
- Upload the SVGs as GitHub attachments using `gh pr create` or `gh pr edit` with `--body-file` and a repeated `--attach PATH` for every SVG. If the PR creation tool cannot upload attachments, upload them in the body edit immediately after creation. GitHub CLI can publish a PR or body edit even when some uploads fail.
- From the skill directory run `python3 scripts/verify_codeviz.py OWNER/REPO PR_NUMBER MERGE_BASE_SHA HEAD_SHA SVG [SVG ...]` before requesting review or reporting completion. It reads the published body, checks GitHub's rendered image tags and actual comparison, and downloads each attachment to compare its bytes with the corresponding local SVG. Treat any failure as a publication blocker until corrected.
- Recheck the remote head and comparison base before publishing. If either changes, rerun the source gate and regenerate against the new pair or remove the section if the gate no longer passes. Repeat this process whenever this workflow pushes to or updates an existing PR, including follow-up fixes and rebases. Preserve the rest of the PR body when replacing or removing the section.

## Safety

- This skill authorizes the PR workflow, including pushing the branch and creating the PR, but never force-pushes or alters unrelated changes.
- Ask before changing repository settings, enabling integrations, changing branch protection, or using a different remote.
