#!/bin/sh
# Print every SKILL.md in the repo.
cd "$(dirname "$0")/.." && find skills -name SKILL.md | sort
