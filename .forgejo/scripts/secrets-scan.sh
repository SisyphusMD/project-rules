#!/usr/bin/env bash
# secrets-scan.sh <gitleaks> <base sha> <head sha>: fail when the history of the pull request's head
# holds a secret. <gitleaks> is an absolute path. Runs in the checkout of that head, whose files and
# history the pull request wrote.
set -euo pipefail

gitleaks=$1 base=$2 head=$3
# Exit code for a secret found; gitleaks itself exits 1 for its own errors too.
found=9
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

# When git fails, gitleaks scans what it got, even nothing, and exits 0. It logs an error only if git
# wrote one, so this git keeps the exit code of the `git log` that gitleaks reads.
mkdir "$work/bin"
cat > "$work/bin/git" <<WRAPPER
#!/usr/bin/env bash
code=0
"$(command -v git)" "\$@" || code=\$?
case " \$* " in *" log "*) echo "\$code" > "$work/git-exit" ;; esac
exit "\$code"
WRAPPER
chmod +x "$work/bin/git"

run_gitleaks() { # <repository> <git log options and commit>
  local code=0
  rm -f "$work/git-exit"
  # From inside the repository, because gitleaks takes .gitleaksignore from its working directory. It
  # skips a line that carries its allow comment, which a pull request can add to its own secret.
  (cd "$1" && PATH="$work/bin:$PATH" "$gitleaks" git --no-banner --no-color --redact \
    --exit-code "$found" --ignore-gitleaks-allow --log-opts="$2" .) >> "$work/log" 2>&1 || code=$?
  if [ "$code" = 0 ] && { [ "$(cat "$work/git-exit" 2>/dev/null)" != 0 ] || grep -q ' ERR ' "$work/log"; }; then
    echo "git failed under the scan, so the history was not read to its end." >> "$work/log"
    code=1
  fi
  return "$code"
}

scan() { # <repository> <commit>
  # gitleaks reads `git log -p`, which leaves out what git takes for binary: a file with a NUL byte,
  # or any path the checkout's own .gitattributes names (--text shows both). It also leaves out what
  # only a merge commit adds, unless the merge is compared with a fresh merge of its parents. Git can
  # do that for two parents; a merge of more is compared with each of them. That can report an old
  # finding again under the merge's own commit, which then needs its own line in .gitleaksignore.
  : > "$work/log"
  run_gitleaks "$1" "--text --diff-merges=remerge $2" || return
  run_gitleaks "$1" "--text --diff-merges=separate --min-parents=3 $2"
}

in_control() {
  git -C "$work/$hidden" -c user.name=control -c user.email=control@example.invalid \
    -c commit.gpgsign=false "$@"
}

must_exit() { # <expected code> <what is wrong otherwise> <commit>
  local code=0
  scan "$work/$hidden" "$3" || code=$?
  if [ "$code" != "$1" ]; then
    cat "$work/log" >&2
    echo "The scan $2 ($hidden, exit $code), so it cannot be trusted." >&2
    exit 1
  fi
}

# First a made-up secret, hidden in each of those ways, has to be found, and a failure of git noticed.
# In two halves, so that this file does not hold what the scan looks for.
secret="ghp_""x7Kq2mZ9vB4nT6wR1yL8cD3fH5jP0sGaEuVi"
for hidden in attributes nul comment merge octopus; do
  git init -q -b main "$work/$hidden"
  in_control commit -q --allow-empty -m one
  line="token = \"$secret\""
  case $hidden in
    attributes) echo '* -diff' > "$work/$hidden/.gitattributes" ;;
    comment) line="$line # gitleaks:""allow" ;;
  esac
  printf '%s\n' "$line" > "$work/$hidden/file"
  [ "$hidden" != nul ] || printf '\0' >> "$work/$hidden/file"
  in_control add file
  case $hidden in
    merge | octopus)
      # A commit made from the tree with the secret and from parents that do not have it.
      parents=()
      for name in two three four; do
        parents+=(-p "$(in_control commit-tree -p HEAD -m "$name" 'HEAD^{tree}')")
      done
      [ "$hidden" = octopus ] || parents=("${parents[@]:0:4}")
      in_control update-ref HEAD "$(in_control commit-tree "${parents[@]}" -m secret "$(in_control write-tree)")"
      ;;
    *) in_control commit -q -m secret ;;
  esac
  must_exit "$found" "missed a made-up secret" HEAD
done
must_exit 1 "did not notice that git failed" 1111111111111111111111111111111111111111

# Allowlists come from the base only, so a pull request cannot allowlist its own secret.
for list in .gitleaks.toml .gitleaksignore; do
  rm -rf "$list"
  if git cat-file -e "$base:$list" 2>/dev/null; then git show "$base:$list" > "$list"; fi
done
# Only the head's history: the clone also holds issue-archive (rule 21), whose nightly copy of issue
# text is not code and would fail every pull request on a hex string quoted in an issue.
code=0
scan . "$head" || code=$?
cat "$work/log"
exit "$code"
