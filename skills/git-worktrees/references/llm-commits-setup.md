# LLM commit messages

Worktrunk sends a prompt with the diff, branch and recent commits to the stdin of `[commit.generation] command` in `~/.config/worktrunk/config.toml`, and reads the message from stdout. Any tool with that contract works.

| Tool | `command` |
| --- | --- |
| Ollama (local, for firewalled environments) | `ollama run llama3.2 --nowordwrap` |
| llm CLI | `llm -m claude-haiku-4.5` |
| aichat | `aichat -m claude:claude-haiku-4.5` |
| Claude Code | `MAX_THINKING_TOKENS=0 claude -p --no-session-persistence --model=haiku --tools='' --safe-mode --setting-sources='user' --system-prompt=''` |
| Codex, OpenCode, Pi | Copy the current command from `wt config --help`; flags and model names change |

`--no-session-persistence` keeps these calls out of `claude --continue` history. Check a setup with `wt step commit --dry-run`, which calls the tool but does not commit.

Without a command, commits still happen with a message built from file names. `wt merge` squashes by default, so use `--no-squash` to keep your own messages. Older `wt` versions were reported to wait on stdin at the squash step.

## Where it is used

`wt step commit`, `wt step squash`, `wt merge` and, with `[list] summary = true`, the summaries in `wt list --full` and the `wt switch` picker.

## Custom template

```toml
[commit.generation]
command = "llm -m claude-haiku-4.5"
template = """
Write a single-line conventional commit message (max 72 chars). Output only the message.

Branch: {{ branch }}
{{ git_diff_stat }}
{{ git_diff }}
"""
```

`template` can use `git_diff`, `git_diff_stat`, `branch`, `repo` and `recent_commits`. `squash-template` adds `commits` and `target_branch`.
