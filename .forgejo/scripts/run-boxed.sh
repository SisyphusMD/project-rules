#!/usr/bin/env bash
# Runs a command in a container with this commit's files. Copied to the same path in each repo that uses it.
#
# Usage: .forgejo/scripts/run-boxed.sh [options] [--] <command>...
#   --list <file>    Install the Python packages of this list first. It needs hashes, and names from the package
#                    index the image is set to, not addresses. Repeatable.
#   --files <path>   Give the container only this path of the commit, seen from the top of the repo.
#                    Without it the container gets all of it. Repeatable.
#   --tool <file>    Put this program into the container's /usr/local/bin, under the name given here even if that
#                    is a link. Nothing about it is checked, so check its checksum before. Repeatable.
#   --input <path>   Put this file or folder into the container's /tmp/input, as it is now. Repeatable.
#                    Everything in a folder goes in, hidden files included, so never give it a folder that
#                    holds a login or a .git with one. Links in it stay links.
#   --network        Give the command a network. It can then send out everything it was given, so use this
#                    only for a command that needs it, and with --files.
#   --timeout <s>    Stop the command after this many seconds (default 900).
#
# The image is the one line in .forgejo/box-image that isn't a comment, with its digest. It needs bash, tar,
# timeout, install and, for --list, python3 with pip, and it has to run as root.
# The command starts in a folder with the commit's files, without .git, and has 3 GB of memory. It gets no variables, no
# mounts and no Docker, and without --network no network. The packages are downloaded in another container, which
# has a network and gets only the lists. Nothing is copied back: the caller gets the output and the exit code.
set -euo pipefail

self=$(realpath -- "$0")

usage() {
  echo "run-boxed.sh: $1" >&2
  sed -n 's/^# \(Usage: .*\)/\1/p' "$self" >&2
  exit 2
}

# Sets $path to the whole path of $1, without following the last part when that is a link.
locate() {
  [ -e "$1" ] || usage "$1 does not exist"
  path=$(realpath -s -- "$1")
  [[ $1$path != *$'\n'* && ${path##*/} =~ ^[A-Za-z0-9_][A-Za-z0-9._+-]*$ ]] || usage "$1 has a name this script doesn't take"
}

lists=() files=() tools=() inputs=() network=(--network none) limit=900
while [ "$#" -gt 0 ]; do
  case "$1" in
    --list | --files | --tool | --input | --timeout)
      [ "$#" -gt 1 ] && [ -n "$2" ] || usage "$1 needs a value"
      case "$1" in
        --list)
          locate "$2"
          packages=$(grep -vE '^[[:space:]]*(#|$)' "$path") || usage "$2 has no package"
          [[ $packages == *--hash=* && $packages != *://* ]] || usage "$2 needs packages with hashes, not addresses"
          lists+=("$path")
          ;;
        --files) files+=("$2") ;;
        --tool)
          [ -f "$2" ] || usage "$2 is not a file"
          locate "$2"
          tools+=("$path")
          ;;
        --input)
          locate "$2"
          [ ! -L "$path" ] || usage "$2 is a link"
          inputs+=("$path")
          ;;
        --timeout) limit=$2 ;;
      esac
      shift 2
      ;;
    --network) network=() && shift ;;
    --) shift && break ;;
    -*) usage "unknown option $1" ;;
    *) break ;;
  esac
done
[ "$#" -gt 0 ] || usage "no command"
[[ $limit =~ ^[1-9][0-9]{0,4}$ ]] || usage "--timeout needs a number of seconds"

cd "$(dirname "$self")/../.."
image=$(grep -vE '^[[:space:]]*(#|$)' .forgejo/box-image) || true
[[ $image =~ ^[a-z0-9][A-Za-z0-9./:_-]*@sha256:[0-9a-f]{64}$ ]] || usage ".forgejo/box-image needs one image with its digest"
git diff --quiet HEAD || echo "changes that aren't committed are left out: this runs the files of $(git rev-parse --short HEAD)" >&2

limits=(--rm --cap-drop=ALL --security-opt=no-new-privileges:true --memory=3g --memory-swap=3g --pids-limit=1024)
marker=$(od -An -N16 -tx1 /dev/urandom | tr -d ' \n')
[[ $marker =~ ^[0-9a-f]{32}$ ]] || { echo "no marker for the log, so nothing was run" >&2; exit 1; }
name=run-boxed-${marker:0:16}
work=$(mktemp -d)
client=
finish() {
  # The client first: while it still fetches the image there's no container yet, and it would start one later.
  if [ -n "$client" ]; then
    kill -KILL "$client" 2>/dev/null || true
    wait "$client" 2>/dev/null || true
  fi
  docker rm -fv "$name-get" "$name" >/dev/null 2>&1 || true
  rm -rf "$work"
  printf '\n::%s::\n' "$marker"
}
ended() { client= && exit "$1"; }
trap finish EXIT
trap 'exit 130' INT TERM
# The runner reads `::` lines in a log as commands. Off until the end.
echo "::stop-commands::$marker"

# What the container gets, as archives in one archive. The commit's files come from an index of their own and not from
# `git archive`, which leaves out what .gitattributes marks export-ignore.
mkdir "$work/in" "$work/tree"
export GIT_INDEX_FILE="$work/index"
git read-tree HEAD
git ls-files -z --error-unmatch -- "${files[@]}" >"$work/names"
git checkout-index -z --stdin --prefix="$work/tree/" <"$work/names"
unset GIT_INDEX_FILE
tar -C "$work/tree" -cf "$work/in/files.tar" .
tar -cf "$work/in/tools.tar" -T /dev/null
tar -cf "$work/in/input.tar" -T /dev/null
same=$(printf '%s\n' "${tools[@]##*/}" | sort | uniq -d)$(printf '%s\n' "${inputs[@]##*/}" | sort | uniq -d)
[ -z "$same" ] || { echo "two programs or two inputs have the same name" >&2; exit 2; }
for path in "${tools[@]}"; do
  tar -C "$(dirname "$path")" -rhf "$work/in/tools.tar" "./$(basename "$path")"
done
for path in "${inputs[@]}"; do
  tar -C "$(dirname "$path")" -rf "$work/in/input.tar" "./$(basename "$path")"
done

# docker runs in the background, because bash answers a signal only once it isn't waiting for a command.
if [ "${#lists[@]}" -gt 0 ]; then
  # A list may lack the line end after its last line.
  for path in "${lists[@]}"; do cat "$path"; echo; done >"$work/in/list"
  docker run -i --name "$name-get" "${limits[@]}" "$image" timeout -k 30 300 bash -ec '
    cat > /tmp/list
    python3 -m pip download -q --no-deps --require-hashes --only-binary :all: -d /tmp/wheels -r /tmp/list >&2
    tar -C /tmp/wheels -cf - .
  ' <"$work/in/list" >"$work/in/wheels.tar" &
  client=$!
  wait "$client" || ended "$?"
  client=
fi

tar -C "$work/in" -cf "$work/all.tar" .
docker run -i --name "$name" "${limits[@]}" "${network[@]}" "$image" timeout -k 30 "$limit" bash -ec '
  mkdir /tmp/in /tmp/input /tmp/tools /tmp/wheels /tmp/work
  unpack() { tar --no-same-owner -C "$1" -xf "$2"; }
  unpack /tmp/in -
  unpack /tmp/work /tmp/in/files.tar
  unpack /tmp/input /tmp/in/input.tar
  unpack /tmp/tools /tmp/in/tools.tar
  for tool in /tmp/tools/*; do
    [ ! -e "$tool" ] || install -m 0755 "$tool" /usr/local/bin/
  done
  if [ -e /tmp/in/list ]; then
    unpack /tmp/wheels /tmp/in/wheels.tar
    python3 -m pip install -q --break-system-packages --root-user-action=ignore --no-index --find-links /tmp/wheels \
      --no-deps --require-hashes -r /tmp/in/list
  fi
  cd /tmp/work
  exec -- "$@" </dev/null
' box "$@" <"$work/all.tar" 2>&1 &
client=$!
wait "$client" || ended "$?"
client=
