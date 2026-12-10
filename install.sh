#!/bin/sh
# Install the Ejecutivo-Técnico output style and the explicar skill.
# Claude Code gets symlinks to this repo, so editing the repo updates it.
# Codex gets a copy of the skill (re-run after changes) and the persona in its AGENTS.md.
set -eu

REPO=$(cd "$(dirname "$0")" && pwd)
CLAUDE_DIR=${CLAUDE_DIR:-$HOME/.claude}
CODEX_DIR=${CODEX_DIR:-$HOME/.codex}
STAMP=$(date +%Y%m%d-%H%M%S)

# Move an existing non-symlink target out of the way. Never into skills/:
# a backup left there would load as a second skill with the same name.
park() {
  if [ -e "$1" ] && [ ! -L "$1" ]; then
    mkdir -p "$2/backups"
    mv "$1" "$2/backups/$(basename "$1").$STAMP"
    echo "backed up $1 -> $2/backups/$(basename "$1").$STAMP"
  fi
}

mkdir -p "$CLAUDE_DIR/skills" "$CLAUDE_DIR/output-styles"
park "$CLAUDE_DIR/skills/explicar" "$CLAUDE_DIR"
ln -sfn "$REPO/skills/explicar" "$CLAUDE_DIR/skills/explicar"
park "$CLAUDE_DIR/output-styles/ejecutivo-tecnico.md" "$CLAUDE_DIR"
ln -sfn "$REPO/output-styles/ejecutivo-tecnico.md" "$CLAUDE_DIR/output-styles/ejecutivo-tecnico.md"
echo "Claude Code: skill and output style linked from $REPO"

if [ -d "$CODEX_DIR" ]; then
  mkdir -p "$CODEX_DIR/skills"
  # A copy this script made earlier is replaced; anything else is backed up first.
  if [ -f "$CODEX_DIR/skills/explicar/.installed-by-ejecutivo-tecnico" ]; then
    rm -rf "$CODEX_DIR/skills/explicar"
  else
    park "$CODEX_DIR/skills/explicar" "$CODEX_DIR"
    rm -f "$CODEX_DIR/skills/explicar"
  fi
  cp -R "$REPO/skills/explicar" "$CODEX_DIR/skills/explicar"
  touch "$CODEX_DIR/skills/explicar/.installed-by-ejecutivo-tecnico"
  echo "Codex: skill copied"
  if [ -f "$CODEX_DIR/AGENTS.md" ]; then
    python3 -I "$REPO/codex/apply_persona.py" "$CODEX_DIR/AGENTS.md" || echo "Codex: persona not applied (see message above)"
  fi
fi

cat <<'EOF'

To make it the default in Claude Code, set in settings.json:
  "outputStyle": "Ejecutivo-Técnico"
If gentle-ai manages your persona, switch it to custom first, or its sync puts its own style back.
EOF
