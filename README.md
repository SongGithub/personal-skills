# personal-skills

A Claude Code plugin marketplace for running a job search well: evaluate roles honestly, screen them against your own criteria, tailor CVs, and keep documents consistent.

## Plugins

| Plugin | Description |
|--------|-------------|
| `job-search` | The job-search workflow: evaluation, screening, tailoring, filing, and the skills built around it. |
| `document-design` | A reusable HTML document design system — design tokens, print-to-PDF rules — for CVs, one-pagers and short reports. |
| `knowledge-wiki` | Deeply synthesize sources into a personal knowledge base that is easy to retrieve and evidence-check. |
| `communication-style` | A direct, plain-spoken, Australian-English writing style for anything an assistant drafts. |
| `finance` | Portable stock research, strategy comparison, execution planning and risk review for CFO assistants. |
| `home-assistant` | Diagnose and recover Home Assistant deployments running in Synology Container Manager. |

### Skills

| Skill | Purpose |
|-------|---------|
| `job-screening-criteria` | Screening rules and evidence gates. Holds the configuration contract. |
| `job-application-preparation` | Evaluate fit, tailor CVs and cover letters, prepare interviews. |
| `job-application-pipeline` | Posting → tailored CV → PDF → archive → tracker. |
| `cv-generate-and-attach` | Generate a CV for a tracked role and attach it, then verify. |
| `job-board-search` | Discover new postings, deduplicate, rank by fit. |
| `skill-gap-plan` | Gap heatmap and learning plan from tracked roles vs. profile. |
| `trello-card-rules` | Duplicate detection, title format and lane placement for Trello. |
| `first-principles-startup` | First-principles reasoning for a startup or a job search (中文). |
| `native-reminders-and-github` | Create and verify reminders in a native provider, and verify GitHub auth and push access. |
| `document-design` | The HTML/CSS design system CVs are rendered with. |
| `communication-style` | Writing style for drafted prose. |
| `knowledge-compounding` | Ingest sources, synthesize durable insights, improve retrieval, and verify wiki quality. |
| `wechat-article-extraction` | Extract readable WeChat article text with source metadata; includes a portable Python helper and ChatGPT handoff. |
| `knowledge-feedback` | Incrementally review new memories and nightly Dream output for a few evidence-backed knowledge candidates; require confirmation before write-back. |
| `human-feedback-loop` | Learn from human corrections and observable manual edits across AI clients; retain authorised lessons and verify later application. |
| `stock-analysis` | A checked four-stage workflow with citations, checkpoints, native-assistant execution and an optional Codex CLI adapter. |
| `synology-home-assistant-recovery` | Diagnose and recover Home Assistant containers on Synology NAS, including restart recovery when requested. |

## Human intervention feedback across AI systems

The canonical [human-feedback-loop policy](skills/human-feedback-loop/SKILL.md)
applies across AI clients and model providers. It defines how to detect user
interventions, repair the active task, retain authorised durable lessons and
check later application. The `knowledge-wiki` plugin packages a generated copy;
edit only the canonical source under `skills/`.

Clients with skill support can load the skill; other clients can use its body in
persistent instructions. Each client must separately configure its memory
connection and standing retention authorisation. Installing the policy does not
enable monitoring or configure other apps. Client-specific adapters should link
to this source instead of maintaining their own version of the core policy.

## Setup

```bash
/plugin marketplace add <owner>/personal-skills
/plugin install job-search@personal-skills
/plugin install document-design@personal-skills
/plugin install knowledge-wiki@personal-skills
/plugin install communication-style@personal-skills
/plugin install finance@personal-skills
/plugin install home-assistant@personal-skills
```

## How to install for OpenClaw

OpenClaw has two separate systems, and mixing them up is the usual failure:

| System | Manifest | Install command | Updates |
|--------|---------|-----------------|---------|
| **Plugins** | `.claude-plugin/marketplace.json` + `plugin.json` | `openclaw plugins install --marketplace ...` | `openclaw plugins update --all` |
| **Skills** | `SKILL.md` | `openclaw skills install ...` | ClawHub installs only |

Use the **plugins** path, because this repository is a marketplace.

```bash
openclaw plugins install --marketplace <owner>/personal-skills job-search
openclaw plugins install --marketplace <owner>/personal-skills document-design
openclaw plugins install --marketplace <owner>/personal-skills knowledge-wiki
openclaw plugins install --marketplace <owner>/personal-skills communication-style
openclaw plugins install --marketplace <owner>/personal-skills finance
openclaw plugins install --marketplace <owner>/personal-skills home-assistant
```

Check what a marketplace publishes before installing:

```bash
openclaw plugins marketplace list <owner>/personal-skills
```

Then keep it current:

```bash
openclaw plugins update --all --dry-run   # preview
openclaw plugins update --all             # apply
```

### Marketplace source formats

Only `owner/repo` is accepted. These all fail with `unsupported marketplace source`:

```
git:github.com/<owner>/personal-skills@main
github.com/<owner>/personal-skills
github:<owner>/personal-skills
```

**Ref pinning is not supported.** A marketplace install tracks the repository's default
branch, so there is no way to pin a tag or branch. Merge to the default branch before
installing if you want a particular revision.

### Two mistakes that produce confusing errors

**`openclaw plugins install <spec>` without `--marketplace`** treats the argument as an
npm-style plugin package and fails with `extracted package missing package.json`. That
error means the manifest was missing, not that the repo is broken — pass `--marketplace`
and a plugin name.

**`openclaw skills install git:<owner>/<repo>`** fails because git installs expect
`SKILL.md` at the repository root, and this repo keeps skills under `skills/<skill-name>/`.
One repository per skill would be required, and even then skills only auto-update when
installed from ClawHub.

## Layout

Skills live at the repository root under `skills/<skill-name>/`, the cross-tool
[Agent Skills](https://agentskills.io) layout, so Claude Code, Codex and other harnesses read the
same tree. Longer documents that a skill cites live in that skill's `references/` directory.

Each plugin directory holds a manifest plus **a real copy** of the skills it packages:

```
skills/<skill-name>/SKILL.md              the skill itself (canonical source)
skills/<skill-name>/references/*          documents the skill cites
<plugin>/.claude-plugin/plugin.json       plugin manifest
<plugin>/skills/<skill-name>/             a copy, byte-identical to skills/<skill-name>/
```

**Plugin directories must be self-contained — no symlinks.** Claude Code clones the whole
repository, so a relative symlink resolves fine there. Other consumers do not: OpenClaw
copies a single plugin directory out of the marketplace and discards the rest of the repo,
so `../../skills/<name>` resolves to a path that no longer exists and the plugin loads with
**zero skills and no error**. Keep `skills/` canonical and regenerate the copies:

```bash
./scripts/sync-plugins.sh     # after editing anything under skills/
```

`scripts/check-structure.sh` fails if a copy drifts from the source, or if a symlink
reappears under `skills/` or a plugin directory.

## Personal data is deliberately not in this repository

The skills contain the *method*: rubrics, templates, checklists, and writing rules. They
contain no candidate facts. Point `JOB_SEARCH_HOME` at the private KB's job-search
settings folder. Its `integrations.yaml` holds machine-specific paths and tracker settings;
`career_kb_root` points to the canonical career records, and `cv_template` may be an
absolute path to the active, fact-free KB layout template. Generated CVs go under the
configured KB `archive_dir`.

Older local tools may still use `~/.config/job-search/` as a compatibility entry point.
Those files should link to the canonical KB files, not remain a second copy. Archived CVs
and source snapshots are never the active template or evidence source.

Start from the `*.example.*` files shipped alongside each skill and replace the placeholders.
If a required file is missing or unreadable, the skill **stops and names the file** rather than
guessing or falling back to defaults.

### Two trackers, one config

`integrations.yaml` sets `tracker_backend` to either `jira` or `trello`. The
`job-screening-criteria` evidence gate writes a Jira issue; `trello-card-rules` writes a Trello
card. Both are supported and neither hardcodes the other's vocabulary — no "lane" in Jira
terms, no "issue key" in Trello terms. Board, list and project identifiers all come from the
config file, never from a skill.

**Credentials never live in this repository or in `integrations.yaml`.** Every secret is named
by environment variable there (`jira.api_token_env`, `trello.token_env`) and read at call time.

## Guard rails

CI runs these on every push and pull request:

- `scripts/check-principles.sh` — generic rules that need no configuration (real email addresses,
  phone numbers, currency amounts, credential prefixes) plus a private denylist of names, employers
  and personal circumstances.
- `scripts/check-structure.sh` — fails on a symlink under `skills/` or a plugin directory, on a
  plugin copy that has drifted from its canonical skill, on a plugin with no skills, or on a
  `SKILL.md` citing a `references/` file that does not exist.
- `python3 evals/run.py` — 176 assertions across frontmatter validity, reference integrity,
  config-key documentation, description quality, and document-design token compliance.
  The document-design suite also checks the CV template named by
  `integrations.yaml` — the layout template used for CVs. Set
  `JOB_SEARCH_HOME` to the private KB settings folder for local checks; it skips
  on CI where that folder is unavailable.

**The denylist is not stored in this repository.** Publishing a list of the very names and employers
you want to keep private defeats the purpose, so it is supplied at run time from outside:

| Context | Source |
|---------|--------|
| CI | the `PERSONAL_DENYLIST` repository secret |
| Local | `$PERSONAL_DENYLIST_FILE`, then `$JOB_SEARCH_HOME/denylist.txt`; legacy `~/.config/job-search/denylist.txt` is a compatibility fallback |

Without one, the generic checks still run and the script reports that the name checks were skipped.

Run both locally before committing:

```bash
bash scripts/check-principles.sh && bash scripts/check-structure.sh
```

## Adding a new plugin

1. Add the skill at `skills/<skill-name>/SKILL.md`, with any cited documents in `references/`.
   Keep it self-contained: copy in every file it cites rather than reaching into a sibling
   skill, because a plugin directory has to stand alone.
2. Create `<plugin-name>/.claude-plugin/plugin.json`
3. Add the skill to that plugin's list in `scripts/sync-plugins.sh`, then run it
4. Register the plugin in `.claude-plugin/marketplace.json`
5. Check the description passes `python3 evals/run.py --suite description` — the eval suites
   auto-discover new skills

For full authoring guidance, see the [official plugins documentation](https://code.claude.com/docs/en/plugins).

## Stock-analysis workflow

See [stock-analysis](skills/stock-analysis/SKILL.md) for the CFO capability and
[local runtime](skills/stock-analysis/references/runtime.md) for Mac and Codex
commands. The method is versioned here; household profiles and generated reports
stay outside Git. Native-agent execution uses the existing agent model and tools.
Codex is optional and uses an existing ChatGPT login; no Google SDK or cloud
deployment is required.

Run the deterministic workflow tests with:

```sh
python3 -m unittest discover -s tests -p test_stock_analysis.py -v
```

## WeChat article extraction

See [the skill](skills/wechat-article-extraction/SKILL.md) for the extraction procedure
and [ChatGPT instructions](skills/wechat-article-extraction/references/chatgpt.md) for
using the same code in a chat with Python/file tools. ChatGPT does not gain a native
skill installation merely because this repository is on GitHub. Network access is
runtime-dependent; saved HTML can be parsed offline when direct fetching is unavailable.

```sh
python3 skills/wechat-article-extraction/scripts/extract_wechat.py \
  --url 'https://mp.weixin.qq.com/s/ARTICLE_ID' \
  --output /tmp/wechat-article.txt --json-output /tmp/wechat-article.json
python3 scripts/package-wechat-skill.py --output /tmp/wechat-article-extraction.zip
python3 -m unittest discover -s tests -p test_wechat_article_extraction.py -v
```

Keep downloaded articles and outputs outside this public repository.
