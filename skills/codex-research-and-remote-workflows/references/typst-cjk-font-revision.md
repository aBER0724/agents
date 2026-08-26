# Typst/CJK Font Revision Recipe

Use this reference for a Codex Remote Control follow-up that changes the font of an existing Chinese Typst document without changing its content.

## Required sequence

1. Persist a dedicated prompt in the target workspace naming the exact `.typ`, `.pdf`, draft, and marker paths.
2. Start exactly one fresh `turn/start` on the resumed thread with the requested model and reasoning effort.
3. Before editing, inspect actual font availability with Typst/fontconfig or equivalent read-only tools. Record both family names and source files. “IPAGothic” is not evidence of Songti; do not substitute it merely because it renders CJK.
4. Prefer the requested Fangzheng family only if the complete family is installed and recognized. Otherwise select a verified SimSun/宋体 family or a verified system-equivalent Chinese serif family, and record the exact name used.
5. Apply the verified family to all intended CJK scopes: body text, headings, tables, captions, and paragraph text. Keep Latin/math/DOI/URL fallback fonts readable.
6. Compile to the exact same PDF path using the existing template/version. Record the real exit code and warnings.
7. Verify independently: target files exist and are nonempty; PDF page count, byte count, and SHA-256; PyMuPDF text extraction and required Chinese phrases; PDF font objects/subsets with `pdffonts` or a PDF parser; and that the old unverified font is no longer the configured CJK font.
8. Only after `turn/completed`, write/update the marker with the exact fresh turn ID, status, selected font, compile result, and verification hashes.

## Approval details

For `mcpServer/elicitation/request`, read `params._meta.tool_params` and validate the exact `relative_path` or `paths_include_glob`. Accept only the four user-authorized target files and the intended write operation with `{"action":"accept"}`. For command execution, separately validate `params.command`, `params.cwd`, and structured actions; use `{"decision":"accept"}` only for narrowly allowlisted workspace-local font inspection, compilation, and verification. Do not use `acceptForSession`. An approval response is not execution evidence; wait for `item/completed`, then verify the artifact.

## Failure handling

A sandbox or namespace error is a setup failure, not evidence that a font is absent. Do not record an unverified fallback as success. If the turn is still active, keep the same listener/turn alive or reconnect to it; do not start a duplicate turn. If completion never arrives, report the task incomplete and leave the prior artifact/marker untouched rather than fabricating a new result.
