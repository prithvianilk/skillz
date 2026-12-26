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
5. Prepare the Codeviz section using the rules below. Create the PR with a concise summary, testing notes, and the diagram blocks when required. Preserve the user's requested draft/ready state. Verify the published PR and its Codeviz section before requesting review.
6. Request a Codex review on the created PR by posting `@codex review`. Report whether the request was posted successfully.
7. Return the PR URL, base/head branches, check status, and whether the Codex review was requested.

## Codeviz in the PR body

- Resolve the target base and exact pushed head as full commit SHAs. Use the PR comparison merge base and head to inspect the complete PR diff, including both paths of renames and the old paths of deletions.
- Invoke the `codeviz` skill only if the diff includes repository source code. Use repository guidance and layout to identify implementation files, including executable source and code-defined migrations outside `src/`. A diff limited to tests, docs, configuration, assets, generated output, or dependency metadata does not qualify. Mixed PRs qualify when they include implementation changes.
- Pass Codeviz the exact comparison SHAs and request its GitHub PR output. Read source from those commits and ground the diagrams in the full PR comparison. Embed the returned Mermaid blocks directly in a `## Codeviz` section of the PR body, with both SHAs recorded in an HTML comment. Keep the section bounded by `<!-- codeviz:start -->` and `<!-- codeviz:end -->` so it can be replaced without editing other body content.
- Recheck the remote head and comparison base before publishing. After creation, fetch the PR's actual comparison and body. If either SHA changed, reevaluate the source gate and regenerate against the new pair or remove the section if the gate no longer passes. Verify the published body and comparison agree before requesting review or reporting completion. If generation or publication fails, report the blocker and do not report the PR as ready.
- Whenever this workflow pushes or updates an existing PR, including follow-up fixes and rebases, repeat the source gate and refresh the section in the same workflow. Do not reuse diagrams from an older comparison, even if only the base changed. Remove an obsolete section when the source gate no longer passes.

## Safety

- This skill authorizes the PR workflow, including pushing the branch and creating the PR, but never force-pushes or alters unrelated changes.
- Ask before changing repository settings, enabling integrations, changing branch protection, or using a different remote.
