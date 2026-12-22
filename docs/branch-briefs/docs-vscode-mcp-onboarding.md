---
branch: docs/vscode-mcp-onboarding
owner: dot
created: 2026-12-22
status: in-progress
base: origin/main
intent: >
  Make the VS Code hosted OAuth MCP connector independently installable and
  verifiable from the repository README, with an accurate distinction between
  the compact VS Code and general hosted directory tool contracts.
scope:
  in:
    - VS Code install and first read-only tool call instructions
    - Actual registry endpoint and advertised tool contract comparison
  out:
    - Runtime changes, registry publishing, billing or deploy
effort:
  estimate: S
  areas:
    - Public-facing MCP documentation
  risk: low
merge:
  gate: Documentation review and targeted contract verification
  merged_to_main_sha: null
  merged_at: null
---

# VS Code MCP onboarding documentation

## Definition of Done
- [x] Verify the current documented MCP endpoint and tool signatures against source.
- [x] Explain VS Code OAuth setup, a read-only discovery call, and actual registry differences.
- [ ] Verify an authenticated live VS Code tool call (not executed in this documentation pass).
- [ ] Merged to `main` via PR with required checks.
- [ ] Record merge evidence and delete branch.

Documentation-only; no deploy or runtime change.
