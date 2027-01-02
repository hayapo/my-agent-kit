# my-agent-kit

Claude と Codex を Herdr や Rex で動かすための、エージェントのオーケストレーション一式。

| ディレクトリ | 中身 |
|---|---|
| `agent-packages/` | APM のパッケージ（chief-of-agents、herdr-orchestration、rex-orchestration、plan-rename、agent-sandbox） |
| `agent-orchestration/` | `agent-orchestration` と `codex-local` のコマンド、Chief のフック、端末のアプリを判定するスクリプト |
| `herdr-app/mods/task-board/` | herdr-app でタスクとプランを表示する mod |
| `herdr-core/templates/` | Chief とホストのワーカーを起動する hc のテンプレート |

## インストール

dotfiles（chezmoi）が次のように配置する。

1. mise が、GitHub のリリースの `my-agent-kit.tar.gz` を版を固定して入れる（`github:hayapo/my-agent-kit`）。
2. chezmoi が、`~/.config/agent-packages`、`~/.config/agent-orchestration` のスクリプトと `chief-settings.json`、`~/.config/herdr-app/mods/task-board`、`~/.config/herdr-core/templates` の各テンプレートを、mise のインストール先への symlink として置く。
3. APM が、`~/.config/agent-packages` の各パッケージを `path:` の依存として、スキルとフックを配置する。

環境ごとの設定（`config.json`、sandbox の kit など）は dotfiles 側にある。

## リリース

```sh
git tag v0.1.0 && git push origin v0.1.0
```

タグを push すると、GitHub Actions が `git archive` で `my-agent-kit.tar.gz` を作り、build provenance の attestation を付けてリリースする。
テストは `.gitattributes` の `export-ignore` でアーカイブから外す。

## テスト

```sh
for t in tests/test_*.py agent-packages/chief-of-agents/scripts/test_orchestrate.py agent-packages/chief-of-agents/hooks/test_session.py; do python3 -B "$t"; done
for t in agent-orchestration/test_*.sh agent-packages/agent-sandbox/scripts/test_agent_sandbox.sh; do sh "$t"; done
```
