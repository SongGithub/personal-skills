# communication-style

A writing-style plugin: direct, plain-spoken Australian English for anything the assistant drafts, including chat replies, emails, tickets, PR descriptions and documents.

## What it does

- **Australian English spelling:** optimise, prioritise, colour, behaviour.
- **Conclusion first:** lead with the answer, then the detail.
- **Plain and direct:** no preamble, hedging or corporate padding.
- **Anti AI slop:** a checklist of word, phrase, structure, tone and formatting patterns that make text read as machine-written. It draws on Wikipedia's "Signs of AI writing" and other public lists, which the skill cites.
- **Independent review:** drafts meant for other people go to a separate `writing-reviewer` subagent before delivery.
- **On-demand slop check:** when you explicitly ask for an AI slop review, a separate `slop-reviewer` subagent checks the text and reports findings.

## Usage

Lives inside the `personal-skills` marketplace. Install with `/plugin install communication-style@personal-skills`.

The reviewer prompts are in `skills/communication-style/references/`. The skill falls back to a general-purpose subagent with those prompts, so the named agents are optional. To install them as named agents, copy both files into `~/.claude/agents/`.

Adjust the `SKILL.md` to match your own voice. It is a starting point for your own house style.
