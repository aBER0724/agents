# Agent Skills Collection

**285 AI agent skills** curated for coding, research, writing, design, DevOps, security, and more. All skills are local files under `skills/` — no submodules, just clone and use.

## Structure

```text
agent-skills/
├── README.md        ← this file
└── skills/          ← 285 skills (all local, ready to use)
```

## Quick Start

```bash
git clone https://github.com/aber0724/agent-skills.git
cd agent-skills

# Install a skill (example: Claude Code / Codex CLI / Pi)
cp -R skills/<skill-name> ~/.agents/skills/
```

## Source Repositories

The screenshots show a **repository-level source list**. This README keeps the same repository-level format instead of expanding every local skill. `✓` means a corresponding local skill or package is present; `~` means the repository is referenced or the local skills are adapted/same-named rather than verified byte-for-byte; `—` means it is not included.

### Repositories visible in the screenshots

| Repository | Local correspondence |
|---|---|
| [0xNyk/council-of-high-intelligence](https://github.com/0xNyk/council-of-high-intelligence) | ✓ `council-of-high-intelligence` |
| [ComposioHQ/awesome-claude-skills](https://github.com/ComposioHQ/awesome-claude-skills) | — Not included |
| [JimLiu/baoyu-skills](https://github.com/JimLiu/baoyu-skills) | ~ Referenced by `paper-figure` / `paper-write`; package not imported |
| [Orchestra-Research/AI-Research-SKILLs](https://github.com/Orchestra-Research/AI-Research-SKILLs) | — Not included |
| [Trystan-SA/claude-design-system-prompt](https://github.com/Trystan-SA/claude-design-system-prompt) | ✓ `claude-design-system-prompt-main` |
| [WILLOSCAR/research-units-pipeline-skills](https://github.com/WILLOSCAR/research-units-pipeline-skills) | ~ 107 of 108 upstream skill directory names are present locally; `checkpoint-brief` is absent |
| [XiNian-dada/Fuck_My_Shit_Mountain](https://github.com/XiNian-dada/Fuck_My_Shit_Mountain) | ✓ `fuck-my-shit-mountain` |
| [anthropics/skills](https://github.com/anthropics/skills) | — Not included |
| [cexll/myclaude](https://github.com/cexll/myclaude) | — Not included |
| [cnfjlhj/paperreview](https://github.com/cnfjlhj/paperreview) | ✓ `paperreview` |
| [cnfjlhj/writing-anti-ai](https://github.com/cnfjlhj/writing-anti-ai) | ✓ `writing-anti-ai` |
| [dominikmartn/nothing-design-skill](https://github.com/dominikmartn/nothing-design-skill) | ✓ `nothing-design` |
| [emilkowalski/skills](https://github.com/emilkowalski/skills) | ✓ 5 matching skills, including animation and Apple-design skills |
| [expo/skills](https://github.com/expo/skills) | ✓ 23 of 24 upstream skills; `expo-design-system` is absent |
| [flowing-water1/Missions](https://github.com/flowing-water1/Missions) | ✓ 4 of 5 upstream skills; `mission-spec` is absent |
| [obra/superpowers](https://github.com/obra/superpowers) | ✓ All 14 upstream skills |
| [sanyuan0704/sanyuan-skills](https://github.com/sanyuan0704/sanyuan-skills) | ✓ 1 of 6 upstream skills: `code-review-expert` |
| [wanshuiyin/Auto-claude-code-research-in-sleep](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep) | ~ 74 of 82 upstream skill directory names are present locally |
| [win4r/goal-prompt-builder](https://github.com/win4r/goal-prompt-builder) | ✓ `goal-prompt-builder` |
| [yetone/kill-ai-slop](https://github.com/yetone/kill-ai-slop) | ✓ `skill` (kept under the upstream directory name) |
| [zerob13/skills](https://github.com/zerob13/skills) | ✓ Corresponding `ai-slop-taste` skill |
| [zhaoxuya520/reverse-skill](https://github.com/zhaoxuya520/reverse-skill) | ~ Matching reverse-engineering modules are present; extra CTF orchestrator modules are absent |

### Other traceable sources already represented

| Repository | Local correspondence |
|---|---|
| [cloudflare/skills](https://github.com/cloudflare/skills) | ✓ Cloudflare, Agents SDK, Durable Objects, Wrangler, and related skills |
| [kepano/obsidian-skills](https://github.com/kepano/obsidian-skills) | ✓ Obsidian Markdown, Bases, CLI, and JSON Canvas |
| [cnfjlhj/ai-collab-playbook](https://github.com/cnfjlhj/ai-collab-playbook) | ✓ Parent source for `paperreview` and `writing-anti-ai` |
| [blader/humanizer](https://github.com/blader/humanizer) | ✓ `humanizer` |
| [cloudflare/sandbox-sdk](https://github.com/cloudflare/sandbox-sdk) | ✓ `sandbox-sdk` |
| [tianyilt/qzcli_tool](https://github.com/tianyilt/qzcli_tool) | ✓ `qzcli` |
| [joewongjc/feishu-claude-code](https://github.com/joewongjc/feishu-claude-code) | ✓ `feishu-notify` |
| [jamubc/gemini-mcp-tool](https://github.com/jamubc/gemini-mcp-tool) | ✓ `gemini-search` |
| [Galaxy-Dawn/claude-scholar](https://github.com/Galaxy-Dawn/claude-scholar) | ~ Referenced by research and citation workflows |
| [Imbad0202/academic-research-skills](https://github.com/Imbad0202/academic-research-skills) | ~ Referenced by research and visualization workflows |
| [Master-cai/Research-Paper-Writing-Skills](https://github.com/Master-cai/Research-Paper-Writing-Skills) | ~ Referenced by paper-writing workflows |
| [kgraph57/paper-writer-skill](https://github.com/kgraph57/paper-writer-skill) | ~ Referenced by `paper-write` |
| [pedrohcgs/claude-code-my-workflow](https://github.com/pedrohcgs/claude-code-my-workflow) | ~ Referenced by `paper-figure` |
| [cnfjlhj/paper-review-pipeline](https://github.com/cnfjlhj/paper-review-pipeline) | ~ Adapted into `paperreview` |

> The reverse-engineering collection is preserved under the nested `skills/skills/` source tree and also exposed through matching top-level directories. It is kept as a separate source family rather than attributed to unrelated screenshot repositories.

## License

Skills in `skills/` are locally built/adapted unless otherwise noted. Each skill's source repository (if applicable) retains its own license (MIT, Apache 2.0, etc.).
