# Agent Skills Collection

**285 AI agent skills** curated for coding, research, writing, design, DevOps, security, and more. All skills are local files under `skills/` — no submodules, just clone and use.

## Structure

```
agent-skills/
├── README.md        ← this file
└── skills/          ← 285 skills (all local, ready to use)
```

## Quick Start

```bash
git clone https://github.com/aber0724/agent-skills.git
cd agent-skills

# Install a skill (example: for Claude Code / Codex CLI / Pi)
cp -R skills/<skill-name> ~/.agents/skills/
```

## Upstream Repositories

Many skills in this collection are adapted from or inspired by the following open-source repositories. Each repo is listed once — not per skill.

### Multi-Skill Collections

| Repository | Description | Skills in This Collection |
|-----------|-------------|--------------------------|
| [obra/superpowers](https://github.com/obra/superpowers) | Agentic skills framework & methodology | 14 (brainstorming, writing-plans, executing-plans, etc.) |
| [expo/skills](https://github.com/expo/skills) | Agent skills for Expo & EAS | 23 (expo-router, eas-app-stores, expo-dev-client, etc.) |
| [cloudflare/skills](https://github.com/cloudflare/skills) | Skills for building on Cloudflare | 7 (cloudflare, agents-sdk, wrangler, durable-objects, etc.) |
| [kepano/obsidian-skills](https://github.com/kepano/obsidian-skills) | Agent skills for Obsidian | 4 (obsidian-markdown, obsidian-bases, obsidian-cli, json-canvas) |
| [Galaxy-Dawn/claude-scholar](https://github.com/Galaxy-Dawn/claude-scholar) | Semi-automated research assistant | Overlaps with academic research skills |
| [Imbad0202/academic-research-skills](https://github.com/Imbad0202/academic-research-skills) | Research → write → review → finalize | paper-figure, paper-plan, paper-write, etc. |
| [Master-cai/Research-Paper-Writing-Skills](https://github.com/Master-cai/Research-Paper-Writing-Skills) | ML/CV/NLP paper writing skills | paper-plan, paper-write |
| [cnfjlhj/ai-collab-playbook](https://github.com/cnfjlhj/ai-collab-playbook) | AI collaboration for research & writing | writing-anti-ai, paperreview |
| [sanyuan0704/sanyuan-skills](https://github.com/sanyuan0704/sanyuan-skills) | Expert code review | code-review-expert |

### Single-Skill Repositories

| Repository | Local Skill |
|-----------|-------------|
| [0xNyk/council-of-high-intelligence](https://github.com/0xNyk/council-of-high-intelligence) | council-of-high-intelligence |
| [blader/humanizer](https://github.com/blader/humanizer) | humanizer |
| [yetone/kill-ai-slop](https://github.com/yetone/kill-ai-slop) | skill (kill-ai-slop) |
| [XiNian-dada/Fuck_My_Shit_Mountain](https://github.com/XiNian-dada/Fuck_My_Shit_Mountain) | fuck-my-shit-mountain |
| [tianyilt/qzcli_tool](https://github.com/tianyilt/qzcli_tool) | qzcli |
| [joewongjc/feishu-claude-code](https://github.com/joewongjc/feishu-claude-code) | feishu-notify |
| [cloudflare/sandbox-sdk](https://github.com/cloudflare/sandbox-sdk) | sandbox-sdk |
| [jamubc/gemini-mcp-tool](https://github.com/jamubc/gemini-mcp-tool) | gemini-search |
| [cnfjlhj/paper-review-pipeline](https://github.com/cnfjlhj/paper-review-pipeline) | Adapted into paperreview |
| [kgraph57/paper-writer-skill](https://github.com/kgraph57/paper-writer-skill) | Adapted into paper-write |
| [pedrohcgs/claude-code-my-workflow](https://github.com/pedrohcgs/claude-code-my-workflow) | Adapted into paper-figure |

## License

Skills in `skills/` are locally built/adapted unless otherwise noted. Each skill's source repository (if applicable) retains its own license (MIT, Apache 2.0, etc.).