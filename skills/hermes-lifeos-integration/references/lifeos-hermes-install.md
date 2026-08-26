# LifeOS + Hermes implementation record

This reference captures the verified integration lessons from the first Linux/container install. It is evidence for the workflow, not a universal path prescription.

## Official release/tooling

- Source repository used: `danielmiessler/LifeOS`
- Release checkout was obtained with a shallow Git clone over HTTPS.
- Official tools are under `LifeOS/install/skills/LifeOS/Tools/`.
- Core payload is under `LifeOS/install/skills/LifeOS/install/` in the bare skill, but `DeployCore.ts` expects the staged skill root (`<skill-root>/install/skills` and `<skill-root>/install/LIFEOS`), so pass the root of the full LifeOS skill, not the `install/` subdirectory.
- `DetectEnv.ts` and `ScanConflicts.ts` are read-only and should run before any apply step.

## Hermes path mapping

For a Hermes profile whose actual home/config root is not the process user's normal `$HERMES_HOME`, pass the real profile/config root explicitly to the LifeOS tools. In the verified environment:

```text
Hermes config root: <HERMES_HOME>
Hermes skills:      <HERMES_HOME>/skills
LifeOS USER data:   <HERMES_HOME>/lifeos-user/USER
LifeOS USER link:   <HERMES_HOME>/LIFEOS/USER -> <HERMES_HOME>/lifeos-user/USER
```

Use `ScaffoldUser.ts --config-root <hermes-root> --config-dir <separate-lifeos-user-dir> --skill-root <lifeos-skill-root> --apply`, then `LinkUser.ts` with the same roots. Verify the link with `resolve()` and `is_symlink()`.

## Bun child-process requirement

`DeployCore.ts` invokes `Bun.spawnSync(["bun", ...])` internally. Having a Bun binary available by absolute path is insufficient; export its directory in `PATH` before running the tool:

```bash
export PATH=<HERMES_HOME>/.local/bin:$PATH
```

Do not record a missing-binary error as a permanent capability limitation; this is a setup-state fix.

## Generated-schema path compatibility

The current generator `LIFEOS/TOOLS/GenerateKnowledgeSchemaDoc.ts` contains a Claude-oriented output path (`~/.claude/LIFEOS/MEMORY/KNOWLEDGE/_schema.md`) even when `CLAUDE_CONFIG_DIR` is set. When using a non-Claude Hermes root, pass the actual environment overrides and, if necessary, create the expected compatibility directory before the generator runs. Verify both the generated artifact and the intended Hermes runtime tree. Do not modify Hermes config merely to satisfy this LifeOS default.

## Apply verification

Never trust a zero exit code or empty stdout from an installer. After `DeployCore --apply`, verify on disk:

- `<hermes-root>/skills/LifeOS` exists;
- `<hermes-root>/LIFEOS` exists;
- `<hermes-root>/package.json` exists;
- the runtime has the expected top-level entries;
- the user tree and symlink contract pass.

The LifeOS `Doctor.ts --json` command writes its capability manifest under `LIFEOS/MEMORY/STATE`; `Doctor.ts --verify` must return `integrity OK`.

## Overlap decisions

Keep these off unless separately approved:

- LifeOS hooks: overlap with Hermes memory, approvals, tool execution, and persistent context behavior; Claude-oriented hooks do not automatically become Hermes hooks.
- LifeOS Hermes sidecar/plugin mount: it patches Hermes `SOUL.md`, `config.yaml`, plugin enablement, skills external dirs, approvals deny rules, and write-sandbox env. This is a second integration layer and must not run implicitly.
- Pulse, worksweep, derivedsync: background services/cron overlap with Hermes gateway and cron ownership; Linux/container installations should skip the macOS `launchd` path.
- LifeOS skill collisions: use `ScanConflicts` and leave foreign existing skill directories untouched; do not merge unrelated skills by hand.

## Onboarding boundary

Start the TELOS interview only after Core and Doctor verification. Write onboarding answers into LifeOS's separate USER tree. Do not merge them into Hermes `MEMORY.md`, `USER.md`, `SOUL.md`, or gateway configuration without a separate explicit decision.
