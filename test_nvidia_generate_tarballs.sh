#!/bin/sh
set -e

SCRIPT=nvidia-generate-tarballs.sh

# Syntax check for POSIX sh
sh -n "$SCRIPT"

# No bashism [[ ... ]]
if grep -q '\[\[' "$SCRIPT"; then
    echo "Found bashism [[ in $SCRIPT" >&2
    exit 1
fi

# [ must use =, not ==
if grep -E '\[.*==.*\]' "$SCRIPT"; then
    echo "Found bashism == inside [ in $SCRIPT" >&2
    exit 1
fi

# printf format strings must not embed variables directly
if grep -E 'printf\s+"[^"]*\$[A-Za-z_{]' "$SCRIPT"; then
    echo "Found printf with variable in format string in $SCRIPT" >&2
    exit 1
fi
