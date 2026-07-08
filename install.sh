#!/usr/bin/env bash
set -euo pipefail

REPO="MicoDevPH/agent-skills"
BRANCH="main"
SKILL="tailwind-v4-grader"
DEST="${HOME}/.agents/skills/${SKILL}"

echo "Installing ${SKILL} to ${DEST}..."

# Create target directory
mkdir -p "${DEST}"

# Download and extract only the skill directory from the repo
curl -fsSL "https://github.com/${REPO}/archive/${BRANCH}.tar.gz" \
  | tar xz -C "${DEST}" --strip-components=2 "${REPO}-${BRANCH}/${SKILL}/"

echo "Done! ${SKILL} installed to ${DEST}"
echo "Restart opencode or reload your config to use it."
