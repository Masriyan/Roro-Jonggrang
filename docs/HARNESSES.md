# Harnesses

The skills follow the open [Agent Skills](https://agentskills.io/specification) format: a folder with a `SKILL.md`. There is one copy of each skill in this repository. Only the place where it is installed differs.

## Where each harness looks

| Harness | Installer target | Project folder | User folder | Documentation |
|---|---|---|---|---|
| Claude Code | `claude` | `.claude/skills` | `~/.claude/skills` | [Skills](https://code.claude.com/docs/en/skills) |
| OpenAI Codex | `agents` | `.agents/skills` | `~/.agents/skills` | [Skills](https://developers.openai.com/codex/skills) |
| opencode | `agents` | `.agents/skills` | `~/.agents/skills` | [Skills](https://opencode.ai/docs/skills/) |
| Gemini CLI | `agents` | `.agents/skills` | `~/.agents/skills` | [Skills](https://geminicli.com/docs/cli/skills/) |
| Antigravity | `agents` | `.agents/skills` | `~/.agents/skills` | [Skills](https://antigravity.google/docs/skills) |
| Cursor | `agents` | `.agents/skills` | `~/.agents/skills` | [Skills](https://cursor.com/docs/context/skills) |
| GitHub Copilot | `agents` | `.agents/skills` | `~/.agents/skills` | [Skills](https://docs.github.com/en/copilot/concepts/agents/about-agent-skills) |
| Devin / Windsurf | `agents` | `.agents/skills` | `~/.agents/skills` | [Skills](https://docs.windsurf.com/windsurf/cascade/skills) |

These paths were taken from the documentation on 18 December 2026. They can change. If a skill does not appear, check the linked page.

opencode and Cursor also read `.claude/skills`. If you install both targets, they may find two copies of the same skill. Install one target if that bothers you.

## Plugins and extensions

The repository is also a plugin, and its own marketplace.

| Harness | Reads | Install | Remove | Tested |
|---|---|---|---|---|
| Claude Code | `.claude-plugin/` | `claude plugin marketplace add Masriyan/Roro-Jonggrang`, then `claude plugin install roro-jonggrang@roro-jonggrang` | `claude plugin uninstall roro-jonggrang` | Yes |
| Codex | `.agents/plugins/marketplace.json`, `plugin.json` | `codex plugin marketplace add Masriyan/Roro-Jonggrang`, then `codex plugin add roro-jonggrang@roro-jonggrang` | `codex plugin remove roro-jonggrang@roro-jonggrang` | Yes |
| Gemini CLI | `gemini-extension.json` | `gemini extensions install https://github.com/Masriyan/Roro-Jonggrang` | `gemini extensions uninstall roro-jonggrang` | Yes |
| Antigravity | `plugin.json` | `agy plugin install https://github.com/Masriyan/Roro-Jonggrang` | `agy plugin uninstall roro-jonggrang` | Yes |
| Copilot CLI | `plugin.json` | `copilot plugin install Masriyan/Roro-Jonggrang` | See its documentation | No, from documentation |
| Cursor | `plugin.json` | Use the installer below | | No, from documentation |

"Tested" means that version 1.0.0 was installed from a local copy of the repository and all 13 skills were found. `plugin.json` follows the open [Agent Plugins](https://agent-plugins.org) format.

In Claude Code, plugin skills carry the plugin name: `/roro-jonggrang:rj-gate`. Install either the plugin or the folders for a harness, not both.

## Installer

```bash
bash install.sh --target agents                        # for your user account
bash install.sh --target agents --project ~/work/app   # for one project
bash install.sh --target agents --uninstall
```

It exits with 1 if it kept a skill that differs from this version. Use `--force` to replace it.

## Manual installation and Windows

Copy the folders inside `skills/` into the folder from the table. In PowerShell, from the repository:

```powershell
New-Item -ItemType Directory -Force "$HOME\.agents\skills" | Out-Null
Copy-Item -Recurse -Force .\skills\rj-* "$HOME\.agents\skills\"
```

`-Force` overwrites skills with the same name. `install.sh` also runs in WSL and Git Bash. `offline.sh` needs Linux; elsewhere use a container with networking disabled.

## Harnesses without skill support

For Aider, Zed, Junie, Amp and any tool that reads `AGENTS.md` or another instruction file:

1. Copy `skills/` into your project, for example as `tools/roro-jonggrang/`.
2. Paste [AGENTS.snippet.md](../adapters/AGENTS.snippet.md) into your project's instruction file and adjust the path.

The snippet tells the agent which file to read for which task, so it does not load everything at once. In Aider, add the file with `read: AGENTS.md` in `.aider.conf.yml`.

In a plain chat, paste one `SKILL.md`. Start with `rj-gate`.

## Capabilities

| Skill needs | If the harness cannot |
|---|---|
| Run commands | The agent writes the commands, you run them and paste the output |
| A browser | Visual QA is `NOT RUN`, or you supply screenshots |
| Subagents or a second session | Start a new session for independent review |
| Network isolation | Use a container, or mark the affected checks `NOT RUN` |

## Check that it works

Ask: *"Which skills starting with rj- do you have?"* You should see 13.

If some are missing although they are installed, you may have too many skills. Codex, for example, shortens its list when hundreds of skills are present, so names late in the alphabet drop out of it. Remove skills you do not use, or install these into the project with `--project`, which lists them first. You can also give the agent the path of the `SKILL.md`.
