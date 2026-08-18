# Agent Skills Collection

**263 AI agent skills** — curated and organized for coding, research, writing, design, DevOps, and more.

## Repository Structure

```
agent-skills/
├── README.md                         ← This file
├── .gitmodules                       ← Submodule definitions
├── skills/                           ← ~228 locally-built/custom skills (actual files)
├── external/                         ← 11 git submodules pointing to official upstream repos
│   ├── superpowers/                  ← obra/superpowers (14 skills)
│   ├── expo-skills/                  ← expo/skills (23 skills, MIT)
│   ├── cloudflare-skills/            ← cloudflare/skills (7+ skills)
│   ├── obsidian-skills/              ← kepano/obsidian-skills (4+ skills)
│   ├── council-of-high-intelligence/ ← 0xNyk/council-of-high-intelligence
│   ├── humanizer/                    ← blader/humanizer
│   ├── kill-ai-slop/                 ← yetone/kill-ai-slop
│   ├── ai-collab-playbook/           ← cnfjlhj/ai-collab-playbook
│   ├── sanyuan-skills/               ← sanyuan0704/sanyuan-skills
│   ├── fuck-my-shit-mountain/        ← XiNian-dada/Fuck_My_Shit_Mountain
│   └── qzcli-tool/                   ← tianyilt/qzcli_tool
```

## Quick Start

```bash
# Clone with submodules
git clone --recursive https://github.com/aber0724/agent-skills.git
cd agent-skills

# Or if you already cloned without --recursive:
git submodule update --init --recursive

# Install a skill to your agent's skills directory
# (e.g., for Claude Code / Codex CLI)
cp -R skills/<skill-name> ~/.claude/skills/
# or
cp -R external/superpowers/skills/<skill-name> ~/.claude/skills/
```

## External Submodules

Skills from known public GitHub repos are referenced as **git submodules** under `external/`. This keeps them linked to the official source and allows easy updates via `git submodule update --remote`.

### Multi-Skill Repositories

| Submodule | Upstream | Skills Included | Skill Path |
|-----------|----------|----------------|------------|
| `external/superpowers/` | [obra/superpowers](https://github.com/obra/superpowers) | 14 skills (brainstorming, writing-plans, systematic-debugging, etc.) | `external/superpowers/skills/<name>/` |
| `external/expo-skills/` | [expo/skills](https://github.com/expo/skills) (MIT) | 23 skills (expo-router, eas-app-stores, expo-dev-client, etc.) | `external/expo-skills/plugins/expo/skills/<name>/` |
| `external/cloudflare-skills/` | [cloudflare/skills](https://github.com/cloudflare/skills) | 7+ skills (cloudflare, agents-sdk, wrangler, etc.) | `external/cloudflare-skills/skills/<name>/` |
| `external/obsidian-skills/` | [kepano/obsidian-skills](https://github.com/kepano/obsidian-skills) | 4+ skills (obsidian-markdown, obsidian-cli, etc.) | `external/obsidian-skills/skills/<name>/` |
| `external/ai-collab-playbook/` | [cnfjlhj/ai-collab-playbook](https://github.com/cnfjlhj/ai-collab-playbook) | 2 skills (writing-anti-ai, paperreview) | `external/ai-collab-playbook/skills/full/<name>/` |
| `external/sanyuan-skills/` | [sanyuan0704/sanyuan-skills](https://github.com/sanyuan0704/sanyuan-skills) | 1 skill (code-review-expert) | `external/sanyuan-skills/skills/<name>/` |

### Single-Skill Repositories

| Submodule | Upstream | Local Path |
|-----------|----------|------------|
| `external/council-of-high-intelligence/` | [0xNyk/council-of-high-intelligence](https://github.com/0xNyk/council-of-high-intelligence) | Repo root = skill |
| `external/humanizer/` | [blader/humanizer](https://github.com/blader/humanizer) | Repo root = skill |
| `external/kill-ai-slop/` | [yetone/kill-ai-slop](https://github.com/yetone/kill-ai-slop) | `external/kill-ai-slop/skill/` |
| `external/fuck-my-shit-mountain/` | [XiNian-dada/Fuck_My_Shit_Mountain](https://github.com/XiNian-dada/Fuck_My_Shit_Mountain) | `external/fuck-my-shit-mountain/fuck-my-shit-mountain/` |
| `external/qzcli-tool/` | [tianyilt/qzcli_tool](https://github.com/tianyilt/qzcli_tool) | `external/qzcli-tool/skills/qzcli-mcp/` |

---

## Local Skills (`skills/`)

These are locally-built, custom, or adapted skills stored directly in this repo. They are organized by category below.

### 🎓 Academic Research & Paper Writing (40+)

| Skill | Description |
|-------|-------------|
| [arxiv](skills/arxiv/) | Search, download, and summarize arXiv papers |
| [arxiv-search](skills/arxiv-search/) | Retrieve arXiv paper metadata by keyword |
| [semantic-scholar](skills/semantic-scholar/) | Search published venue papers via S2 API |
| [deepxiv](skills/deepxiv/) | Progressive paper reading with DeepXiv |
| [alphaxiv](skills/alphaxiv/) | Quick single-paper lookup with summaries |
| [exa-search](skills/exa-search/) | AI-powered web search with content extraction |
| [openalex](skills/openalex/) | Search academic papers via OpenAlex API |
| [gemini-search](skills/gemini-search/) | AI-powered literature discovery |
| [comm-lit-review](skills/comm-lit-review/) | Communications-domain literature review |
| [research-lit](skills/research-lit/) | Search and analyze research papers |
| [research-wiki](skills/research-wiki/) | Persistent research knowledge base |
| [paper-notes](skills/paper-notes/) | Structured paper notes for core set |
| [citation-verifier](skills/citation-verifier/) | Generate and verify BibTeX entries |
| [citation-audit](skills/citation-audit/) | Zero-context citation verification |
| [citation-diversifier](skills/citation-diversifier/) | Raise citation diversity/density plan |
| [citation-injector](skills/citation-injector/) | Apply citation budget to draft |
| [citation-anchoring](skills/citation-anchoring/) | Regression-check citation anchoring |
| [paper-plan](skills/paper-plan/) | Generate structured paper outline |
| [paper-write](skills/paper-write/) | Draft LaTeX paper section by section |
| [paper-compile](skills/paper-compile/) | Compile LaTeX to PDF with error fixing |
| [paper-figure](skills/paper-figure/) | Generate publication-quality figures |
| [paper-illustration](skills/paper-illustration/) | AI illustrations for academic papers |
| [paper-slides](skills/paper-slides/) | Conference presentation slides |
| [paper-poster](skills/paper-poster/) | Conference poster (A0/A1 + PPTX) |
| [paper-talk](skills/paper-talk/) | End-to-end conference talk pipeline |
| [paper-writing](skills/paper-writing/) | Full paper writing pipeline (W3) |
| [paper-claim-audit](skills/paper-claim-audit/) | Verify paper claims against raw results |
| [latex-scaffold](skills/latex-scaffold/) | Scaffold LaTeX project from draft |
| [latex-compile-qa](skills/latex-compile-qa/) | Compile LaTeX + basic QA |
| [overleaf-sync](skills/overleaf-sync/) | Two-way Overleaf sync via Git bridge |
| [resubmit-pipeline](skills/resubmit-pipeline/) | Text-only resubmit to new venue |
| [rebuttal](skills/rebuttal/) | Submission rebuttal pipeline |
| [writing-systems-papers](skills/writing-systems-papers/) | Structural blueprint for systems papers |
| [formula-derivation](skills/formula-derivation/) | Structured research formula derivation |
| [proof-checker](skills/proof-checker/) | Rigorous mathematical proof verification |
| [proof-writer](skills/proof-writer/) | Write rigorous ML/AI proofs |
| [grant-proposal](skills/grant-proposal/) | Structured grant proposal (KAKENHI, NSF, NSFC, etc.) |
| [meta-optimize](skills/meta-optimize/) | Analyze ARIS usage logs and optimize skills |

### 📊 Survey & Evidence Pipeline (30+)

| Skill | Description |
|-------|-------------|
| [literature-engineer](skills/literature-engineer/) | Multi-route literature expansion (≥1200 candidates) |
| [dedupe-rank](skills/dedupe-rank/) | Deterministic deduplication and core set ranking |
| [pdf-text-extractor](skills/pdf-text-extractor/) | Download PDFs and extract full text |
| [survey-seed-harvest](skills/survey-seed-harvest/) | Extract taxonomy seeds from survey papers |
| [taxonomy-builder](skills/taxonomy-builder/) | Build 2+ level taxonomy from core set |
| [outline-builder](skills/outline-builder/) | Convert taxonomy to bullet outline |
| [outline-budgeter](skills/outline-budgeter/) | Merge/simplify over-fragmented outlines |
| [outline-refiner](skills/outline-refiner/) | Planner-pass coverage + redundancy report |
| [section-mapper](skills/section-mapper/) | Map papers to outline subsections |
| [section-bindings](skills/section-bindings/) | Chapter-level binding before H3 decomposition |
| [section-briefs](skills/section-briefs/) | Chapter-level briefs (H2) |
| [chapter-skeleton](skills/chapter-skeleton/) | Retrieval-informed chapter skeleton |
| [chapter-briefs](skills/chapter-briefs/) | Per-chapter writing briefs |
| [subsection-briefs](skills/subsection-briefs/) | Per-subsection writing briefs (H3) |
| [evidence-binder](skills/evidence-binder/) | Bind evidence IDs to subsections |
| [evidence-draft](skills/evidence-draft/) | Per-subsection evidence packs (NO PROSE) |
| [anchor-sheet](skills/anchor-sheet/) | Extract anchor facts from evidence packs |
| [claim-evidence-matrix](skills/claim-evidence-matrix/) | Section-by-section claim–evidence matrix |
| [claim-matrix-rewriter](skills/claim-matrix-rewriter/) | Rewrite matrix as evidence pack projection |
| [writer-context-pack](skills/writer-context-pack/) | Per-H3 writer context packs |
| [schema-normalizer](skills/schema-normalizer/) | Normalize cross-skill JSONL interfaces |
| [subsection-writer](skills/subsection-writer/) | Write survey prose into per-section files |
| [chapter-lead-writer](skills/chapter-lead-writer/) | Write H2 chapter lead blocks |
| [prose-writer](skills/prose-writer/) | Write full draft from outline + evidence |
| [section-merger](skills/section-merger/) | Merge per-section files into DRAFT.md |
| [transition-weaver](skills/transition-weaver/) | Generate section/subsection transitions |
| [front-matter-writer](skills/front-matter-writer/) | Write Abstract, Intro, Related Work, etc. |
| [draft-polisher](skills/draft-polisher/) | Audit-style editing pass for draft |
| [global-reviewer](skills/global-reviewer/) | Global consistency review for surveys |
| [pipeline-auditor](skills/pipeline-auditor/) | Audit/regression checks for survey pipeline |
| [deliverable-selfloop](skills/deliverable-selfloop/) | Deterministic PASS/FAIL quality gate |
| [terminology-normalizer](skills/terminology-normalizer/) | Normalize terminology across draft |
| [redundancy-pruner](skills/redundancy-pruner/) | Remove repeated boilerplate across sections |
| [style-harmonizer](skills/style-harmonizer/) | De-slot and harmonize paper voice |
| [opener-variator](skills/opener-variator/) | Rewrite subsection openers |
| [limitation-weaver](skills/limitation-weaver/) | Rewrite limitation passages |
| [paragraph-curator](skills/paragraph-curator/) | Structured paragraph curation (select→evaluate→fuse) |
| [argument-selfloop](skills/argument-selfloop/) | Maintain argument ledger + premise check |
| [writer-selfloop](skills/writer-selfloop/) | Writing quality gate self-loop |
| [evidence-selfloop](skills/evidence-selfloop/) | Evidence gap self-loop |
| [subsection-polisher](skills/subsection-polisher/) | Polish single H3 into survey-grade prose |
| [section-logic-polisher](skills/section-logic-polisher/) | Logic coherence pass for H3 files |
| [post-merge-voice-gate](skills/post-merge-voice-gate/) | Detect planner-talk artifacts after merge |
| [evaluation-anchor-checker](skills/evaluation-anchor-checker/) | Audit evaluation/numeric claims |
| [survey-visuals](skills/survey-visuals/) | Draft non-prose visuals (timeline, figures) |
| [table-schema](skills/table-schema/) | Evidence-first table schemas |
| [table-filler](skills/table-filler/) | Fill tables from evidence packs |
| [appendix-table-writer](skills/appendix-table-writer/) | Curate reader-facing appendix tables |
| [agent-survey-corpus](skills/agent-survey-corpus/) | Download survey PDFs for style learning |

### 📝 Writing & Style (10+)

| Skill | Description |
|-------|-------------|
| [grad-paragraph](skills/grad-paragraph/) | Write one survey-quality paragraph |
| [snapshot-writer](skills/snapshot-writer/) | Compact literature snapshot (bullet-first) |
| [human-checkpoint](skills/human-checkpoint/) | Record human sign-off during pipeline |
| [pipeline-router](skills/pipeline-router/) | Select pipeline and set up decisions |
| [workspace-init](skills/workspace-init/) | Initialize workspace with artifact template |
| [unit-planner](skills/unit-planner/) | Generate UNITS.csv from pipeline template |
| [unit-executor](skills/unit-executor/) | Execute exactly one runnable unit |
| [research-pipeline-runner](skills/research-pipeline-runner/) | Run end-to-end pipeline with checkpoints |
| [research-pipeline](skills/research-pipeline/) | Full research pipeline (W1→W2→W3) |
| [research-refine](skills/research-refine/) | Turn vague direction into elegant method plan |
| [research-refine-pipeline](skills/research-refine-pipeline/) | End-to-end refine + experiment plan |
| [research-review](skills/research-review/) | Deep critical review via GPT |
| [result-to-claim](skills/result-to-claim/) | Judge what claims results support |

### 💡 Idea Discovery & Brainstorming (12)

| Skill | Description |
|-------|-------------|
| [idea-brief](skills/idea-brief/) | Lock ideation into single-source brief |
| [idea-creator](skills/idea-creator/) | Generate and rank research ideas |
| [idea-discovery](skills/idea-discovery/) | Full idea discovery pipeline (W1) |
| [idea-discovery-robot](skills/idea-discovery-robot/) | Robotics adaptation of idea discovery |
| [idea-direction-generator](skills/idea-direction-generator/) | Generate direction pool from signal table |
| [idea-signal-mapper](skills/idea-signal-mapper/) | Map paper notes to signal table |
| [idea-screener](skills/idea-screener/) | Screen direction pool with scoring |
| [idea-shortlist-curator](skills/idea-shortlist-curator/) | Converge to shortlist (3-5 directions) |
| [idea-memo-writer](skills/idea-memo-writer/) | Synthesize research idea brainstorm memo |
| [novelty-check](skills/novelty-check/) | Verify idea novelty against literature |
| [novelty-matrix](skills/novelty-matrix/) | Overlap/delta positioning against prior work |
| [kill-argument](skills/kill-argument/) | Adversarial review (two-thread) |

### 🧪 Experiment & GPU Computing (12)

| Skill | Description |
|-------|-------------|
| [experiment-plan](skills/experiment-plan/) | Claim-driven experiment roadmap |
| [experiment-bridge](skills/experiment-bridge/) | Bridge idea discovery to experiment |
| [experiment-queue](skills/experiment-queue/) | SSH job queue for multi-seed experiments |
| [experiment-audit](skills/experiment-audit/) | Audit experiment integrity before claiming |
| [run-experiment](skills/run-experiment/) | Deploy and run ML experiments |
| [monitor-experiment](skills/monitor-experiment/) | Monitor running experiments |
| [analyze-results](skills/analyze-results/) | Analyze ML experiment results |
| [ablation-planner](skills/ablation-planner/) | Design ablation studies |
| [training-check](skills/training-check/) | Monitor training metrics interactively |
| [serverless-modal](skills/serverless-modal/) | Run GPU workloads on Modal |
| [vast-gpu](skills/vast-gpu/) | Rent GPU instances on vast.ai |
| [dse-loop](skills/dse-loop/) | Autonomous design space exploration |

### 📚 Tutorial Creation (10)

| Skill | Description |
|-------|-------------|
| [tutorial-spec](skills/tutorial-spec/) | Define tutorial scope and audience |
| [source-manifest](skills/source-manifest/) | Build source manifest for tutorials |
| [source-ingest](skills/source-ingest/) | Fetch and normalize tutorial sources |
| [source-tutorial-spec](skills/source-tutorial-spec/) | Grounded tutorial contract from sources |
| [concept-graph](skills/concept-graph/) | Build prerequisite DAG for tutorial |
| [module-planner](skills/module-planner/) | Ordered teaching plan from concept DAG |
| [module-source-coverage](skills/module-source-coverage/) | Module-to-source grounding audit |
| [exercise-builder](skills/exercise-builder/) | Verifiable exercises per module |
| [tutorial-context-pack](skills/tutorial-context-pack/) | Writer-ready per-module packs |
| [source-tutorial-writer](skills/source-tutorial-writer/) | Write final tutorial deliverable |
| [tutorial-module-writer](skills/tutorial-module-writer/) | Write tutorial content from module plan |
| [tutorial-selfloop](skills/tutorial-selfloop/) | Tutorial quality gate PASS/FAIL |
| [beamer-scaffold](skills/beamer-scaffold/) | Generate Beamer slides from tutorial |
| [beamer-compile-qa](skills/beamer-compile-qa/) | Compile Beamer deck with build report |

### 🎓 Chinese Thesis (12)

| Skill | Description |
|-------|-------------|
| [thesis-workspace-init](skills/thesis-workspace-init/) | Initialize Chinese thesis workspace |
| [thesis-source-role-mapper](skills/thesis-source-role-mapper/) | Map materials to thesis roles |
| [thesis-chapter-reconstructor](skills/thesis-chapter-reconstructor/) | Restructure paper→thesis narrative |
| [thesis-markdown-aligner](skills/thesis-markdown-aligner/) | Unify terminology, symbols, metrics |
| [thesis-tex-writeback](skills/thesis-tex-writeback/) | Write Markdown → TeX layers |
| [thesis-question-list](skills/thesis-question-list/) | Maintain thesis question list |
| [thesis-citation-enhance-review](skills/thesis-citation-enhance-review/) | Strengthen and verify citations |
| [thesis-visual-layout-planner](skills/thesis-visual-layout-planner/) | Plan figures, flowcharts, layout |
| [thesis-frontmatter-sync](skills/thesis-frontmatter-sync/) | Sync abstract, appendix, frontmatter |
| [thesis-compile-review](skills/thesis-compile-review/) | Compile + warning grading + review |
| [thesis-style-polisher](skills/thesis-style-polisher/) | Final polish, remove AI voice |

### 🎨 Design & UI (10+)

| Skill | Description |
|-------|-------------|
| [apple-design](skills/apple-design/) | Apple HIG design for web |
| [nothing-design](skills/nothing-design/) | Nothing design system |
| [emil-design-eng](skills/emil-design-eng/) | Emil Kowalski's UI polish philosophy |
| [claude-design-system-prompt-main](skills/claude-design-system-prompt-main/) | Design system codex prompt |
| [improve-animations](skills/improve-animations/) | Animation and motion audit |
| [review-animations](skills/review-animations/) | Animation code review |
| [animation-vocabulary](skills/animation-vocabulary/) | Reverse-lookup animation glossary |
| [pixel-art](skills/pixel-art/) | Pixel art SVG illustrations |
| [mermaid-diagram](skills/mermaid-diagram/) | Generate Mermaid diagrams |
| [figure-spec](skills/figure-spec/) | Publication-quality diagrams from JSON |
| [diagram-generator](skills/diagram-generator/) | Diagram generation |
| [ai-slop-taste](skills/ai-slop-taste/) | Audit AI-slop taste across UI and code |

### 🛠️ Code Quality & Review (8+)

| Skill | Description |
|-------|-------------|
| [auto-paper-improvement-loop](skills/auto-paper-improvement-loop/) | Autonomous paper improvement via GPT |
| [auto-review-loop](skills/auto-review-loop/) | Multi-round autonomous review loop |
| [auto-review-loop-llm](skills/auto-review-loop-llm/) | LLM-based auto review loop |
| [auto-review-loop-minimax](skills/auto-review-loop-minimax/) | MiniMax-based auto review loop |
| [code-review-expert](skills/code-review-expert/) | Expert code review (via submodule) |
| [fuck-my-shit-mountain](skills/fuck-my-shit-mountain/) | Comprehensive codebase audit (via submodule) |
| [web-perf](skills/web-perf/) | Web performance analysis |
| [docs-generator](skills/docs-generator/) | Documentation generation |

### 🔒 Security & Reverse Engineering (20+)

| Skill | Description |
|-------|-------------|
| [reverse-engineering](skills/reverse-engineering/) | RE skill pack (CTF, binary, APK, firmware) |
| [api-security](skills/api-security/) | API security testing |
| [apk-reverse](skills/apk-reverse/) | APK reverse engineering |
| [attack-chain](skills/attack-chain/) | Attack chain analysis |
| [binary-diff](skills/binary-diff/) | Binary diffing |
| [browser-automation](skills/browser-automation/) | Browser automation security |
| [dotnet-reverse](skills/dotnet-reverse/) | .NET reverse engineering |
| [edr-bypass-re](skills/edr-bypass-re/) | EDR bypass |
| [firmware-pentest](skills/firmware-pentest/) | Firmware pentesting |
| [ida-reverse](skills/ida-reverse/) | IDA reverse engineering |
| [js-reverse](skills/js-reverse/) | JavaScript reverse engineering |
| [llm-security](skills/llm-security/) | LLM security testing |
| [malware-analysis](skills/malware-analysis/) | Malware analysis |
| [mobile-reverse](skills/mobile-reverse/) | Mobile reverse engineering |
| [patch-diff-exploit](skills/patch-diff-exploit/) | Patch diffing and exploit dev |
| [pentest-tools](skills/pentest-tools/) | Penetration testing tools |
| [pwn-chain](skills/pwn-chain/) | Exploitation chain |
| [radare2](skills/radare2/) | Radare2 reverse engineering |
| [supply-chain-security](skills/supply-chain-security/) | Supply chain security |

### 📋 Task & Mission Management (8)

| Skill | Description |
|-------|-------------|
| [mission](skills/mission/) | Route user input to mission sub-skill |
| [mission-long-task](skills/mission-long-task/) | Decompose complex task into .mission CSV |
| [mission-approved-doc](skills/mission-approved-doc/) | Turn approved design doc into issues CSV |
| [mission-csv-execute](skills/mission-csv-execute/) | Execute all rows in CSV to completion |
| [mission-doc-route](skills/mission-doc-route/) | Route markdown doc to execution path |
| [mission-recovery](skills/mission-recovery/) | Resume interrupted mission work |
| [goal-prompt-builder](skills/goal-prompt-builder/) | Build high-quality /goal commands |
| [artifact-contract-auditor](skills/artifact-contract-auditor/) | Audit workspace against artifact contract |

### 📖 Obsidian (4)

| Skill | Description |
|-------|-------------|
| [obsidian-markdown](skills/obsidian-markdown/) | Obsidian Flavored Markdown |
| [obsidian-bases](skills/obsidian-bases/) | Obsidian Bases (.base files) |
| [obsidian-cli](skills/obsidian-cli/) | Obsidian CLI interaction |
| [json-canvas](skills/json-canvas/) | JSON Canvas files (.canvas) |

### 📝 Patent Pipeline (7)

| Skill | Description |
|-------|-------------|
| [invention-structuring](skills/invention-structuring/) | Structure raw invention into disclosure |
| [prior-art-search](skills/prior-art-search/) | Patent database and literature search |
| [patent-novelty-check](skills/patent-novelty-check/) | Assess patent novelty against prior art |
| [claims-drafting](skills/claims-drafting/) | Draft patent claims |
| [specification-writing](skills/specification-writing/) | Write full patent specification |
| [embodiment-description](skills/embodiment-description/) | Write detailed embodiment descriptions |
| [figure-description](skills/figure-description/) | Generate formal drawing descriptions |
| [jurisdiction-format](skills/jurisdiction-format/) | Compile jurisdiction-specific filing format |
| [patent-review](skills/patent-review/) | External patent examiner review |
| [patent-pipeline](skills/patent-pipeline/) | Full patent drafting pipeline |

### 🔌 Integrations & Automation (8)

| Skill | Description |
|-------|-------------|
| [feishu-notify](skills/feishu-notify/) | Send Feishu/Lark notifications |
| [missive-automation](skills/missive-automation/) | Missive task automation via Rube MCP |
| [expofp-automation](skills/expofp-automation/) | Expofp task automation via Rube MCP |
| [zlib-downloader](skills/zlib-downloader/) | Z-Library ebook download via Telegram |
| [qzcli](skills/qzcli/) | GPU compute on Qizhi platform (via submodule) |
| [taptap-maker--taptap-maker](skills/taptap-maker--taptap-maker/) | TapTap Maker plugin |
| [defuddle](skills/defuddle/) | Extract clean markdown from web pages |
| [slides-polish](skills/slides-polish/) | Per-page slide polish |

### 🎓 Academic Admissions (3)

| Skill | Description |
|-------|-------------|
| [jp-university-admission](skills/jp-university-admission/) | Extract Japanese university admission info |
| [jp-research-proposal](skills/jp-research-proposal/) | Japanese research proposal writing |
| [academic-cold-email](skills/academic-cold-email/) | Academic cold-email to Japanese professors |

### ☁️ Cloudflare (7+)

Available via submodule at `external/cloudflare-skills/skills/`.

| Skill | Description |
|-------|-------------|
| [cloudflare](skills/cloudflare/) | Comprehensive Cloudflare platform skill |
| [agents-sdk](skills/agents-sdk/) | Build AI agents on Cloudflare Workers |
| [cloudflare-email-service](skills/cloudflare-email-service/) | Send/receive transactional emails |
| [durable-objects](skills/durable-objects/) | Cloudflare Durable Objects |
| [workers-best-practices](skills/workers-best-practices/) | Workers production best practices |
| [wrangler](skills/wrangler/) | Cloudflare Workers CLI |
| [sandbox-sdk](skills/sandbox-sdk/) | Build sandboxed applications (local) |

### Other Skills

| Skill | Description |
|-------|-------------|
| [sandbox-sdk](skills/sandbox-sdk/) | Build sandboxed apps (locally adapted from Cloudflare) |
| [humanizer](skills/humanizer/) | Remove AI writing patterns (via submodule) |
| [council-of-high-intelligence](skills/council-of-high-intelligence/) | Multi-persona deliberation (via submodule) |
| [writing-anti-ai](skills/writing-anti-ai/) | AI collaboration writing guidelines (via submodule) |
| [paperreview](skills/paperreview/) | Upload to paperreview.ai (via submodule) |
| [skill (kill-ai-slop)](skills/skill/) | Remove AI slop from web projects (via submodule) |

---

## Most Useful / Popular Skills

These are the most frequently used and impactful skills in this collection:

1. **brainstorming** — Always use before creative work (explores intent, requirements, design)
2. **systematic-debugging** — Rigorous debugging workflow for any bug or test failure
3. **test-driven-development** — TDD workflow before writing implementation code
4. **writing-plans** — Multi-step task planning before touching code
5. **executing-plans** — Execute implementation plans with review checkpoints
6. **paper-writing** — Full pipeline from outline to submission-ready PDF
7. **arxiv** — Quick paper search and download
8. **code-review-expert** — Senior-engineer code review
9. **fuck-my-shit-mountain** — Comprehensive codebase audit
10. **subagent-driven-development** — Parallel task execution with subagents
11. **verification-before-completion** — Verify before claiming done
12. **finishing-a-development-branch** — Clean integration after implementation
13. **requesting-code-review** — Verify work before merging
14. **receiving-code-review** — Rigorously evaluate review feedback
15. **humanizer** — Remove AI writing patterns from prose

---

## Installation

Clone the repo with all submodules:

```bash
git clone --recursive https://github.com/aber0724/agent-skills.git
cd agent-skills

# To install a skill for your agent:
# Claude Code
cp -R skills/<skill-name> ~/.claude/skills/
# Codex CLI
cp -R skills/<skill-name> ~/.codex/skills/
# Pi / Cindy
cp -R skills/<skill-name> ~/.agents/skills/

# For submodule-based skills:
cp -R external/superpowers/skills/<skill-name> ~/.claude/skills/
```

## Updating Submodules

```bash
git submodule update --remote --merge
```

## License

Skills in `skills/` are locally built/adapted unless otherwise noted.
Submodule skills retain their upstream licenses (MIT, Apache 2.0, etc. — see each submodule's LICENSE).