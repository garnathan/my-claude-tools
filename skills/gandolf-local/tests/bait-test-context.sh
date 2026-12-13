#!/usr/bin/env bash
# bait-test-context.sh — cases for the test-context rule of gandolf-bait.sh: a line
# inside any module that a #[cfg(test)] gates is test code, and no other line of a
# source file is. Each case makes a throwaway git repo whose change adds a tokio
# runtime builder, runs gandolf-bait.sh on it, and reads the Rule 9 verdict:
# CERTAIN (library code), ADVISORY (a test) or NONE.
#
#   bash tests/bait-test-context.sh [path/to/gandolf-bait.sh]
#
# Written for bash 3.2, which is what macOS ships.
set -uo pipefail

BAIT="${1:-$(cd "$(dirname "$0")/../assets" && pwd)/gandolf-bait.sh}"
[ -f "$BAIT" ] || { echo "no bait script at $BAIT" >&2; exit 2; }
sb="$(mktemp -d -t bait-cases)" || exit 2
trap 'rm -rf "$sb"' EXIT

RT='        let rt = tokio::runtime::Builder::new_multi_thread().build().unwrap();'
pass=0 fail=0
t() {  # t <name> <want> <got>
    if [ "$2" = "$3" ]; then pass=$((pass + 1)); echo "ok   $1"
    else fail=$((fail + 1)); echo "FAIL $1: got $3, want $2"; fi
}

# verdict <name> <relative path> <file before> <file after>
verdict() {
    local d="$sb/$1" out
    mkdir -p "$d" && cd "$d" || return 2
    git init -q . && git checkout -q -b main 2>/dev/null
    git config user.email cases@example.com && git config user.name cases
    git config commit.gpgsign false
    mkdir -p "$(dirname "$2")"
    printf '%s\n' "$3" > "$2"
    git add -A && git commit -q -m base
    git checkout -q -b change
    printf '%s\n' "$4" > "$2"
    git add -A && git commit -q -m change
    out="$(bash "$BAIT" --base main 2>&1)"
    case "$out" in
        *"CERTAIN — Rule 9"*) echo CERTAIN ;;
        *"ADVISORY — Rule 9"*) echo ADVISORY ;;
        *) echo NONE ;;
    esac
}

three_modules() {  # three_modules <line in support> <line in tests> <line in more>
    printf '%s\n' 'pub fn serve() {}' '' '#[cfg(test)]' 'pub(crate) mod test_support {' '    pub fn helper() {' "$1" '    }' '}' \
        '' '#[cfg(test)]' 'mod tests {' '    #[test]' '    fn a() {' "$2" '    }' '}' \
        '' '#[cfg(test)]' 'mod more_tests {' '    #[test]' '    fn b() {' "$3" '    }' '}'
}
base3="$(three_modules '' '' '')"
t "a runtime in the first of three test modules is a test" ADVISORY \
    "$(verdict first src/lib.rs "$base3" "$(three_modules "$RT" '' '')")"
t "a runtime in the middle of three test modules is a test (the false CERTAIN of before)" ADVISORY \
    "$(verdict middle src/lib.rs "$base3" "$(three_modules '' "$RT" '')")"
t "a runtime in the last of three test modules is a test" ADVISORY \
    "$(verdict last src/lib.rs "$base3" "$(three_modules '' '' "$RT")")"

prod_after() {  # production code after a test module in the middle of the file
    printf '%s\n' 'pub fn a() {}' '#[cfg(test)]' 'mod early_tests {' '    #[test]' '    fn x() {}' '}' '' 'pub fn later() {' "$1" '}' \
        '' '#[cfg(test)]' 'mod tests {' '    #[test]' '    fn y() {}' '}'
}
t "a runtime in production code after a test module is library code" CERTAIN \
    "$(verdict prod-after src/lib.rs "$(prod_after '')" "$(prod_after "$RT")")"

gated_use() {  # a #[cfg(test)] that gates a use, then a production module
    printf '%s\n' '#[cfg(test)]' 'use std::fmt;' 'mod worker {' '    pub fn run() {' "$1" '    }' '}'
}
t "a cfg(test) that gates a use does not make the next module a test" CERTAIN \
    "$(verdict gated-use src/lib.rs "$(gated_use '')" "$(gated_use "$RT")")"

file_mod() {  # a gated module in its own file, then production code
    printf '%s\n' '#[cfg(test)]' 'mod tests;' '' 'pub fn run() {' "$1" '}'
}
t "a gated module in its own file makes no range here" CERTAIN \
    "$(verdict file-mod src/lib.rs "$(file_mod '')" "$(file_mod "$RT")")"

t "a runtime in a file under tests/ is a test" ADVISORY \
    "$(verdict test-file crates/x/tests/it.rs 'fn t() {' "$(printf '%s\n' 'fn t() {' "$RT" '}')")"

attrs_and_strings() {  # an attribute between cfg(test) and mod, and braces in a string
    printf '%s\n' 'pub fn serve() {}' '#[cfg(test)]' '#[allow(clippy::unwrap_used)]' 'mod tests {' '    #[test]' '    fn a() {' \
        '        let s = "} }";' "$1" '    }' '}'
}
t "an attribute line and braces in a string keep the range" ADVISORY \
    "$(verdict attrs src/lib.rs "$(attrs_and_strings '')" "$(attrs_and_strings "$RT")")"

same_line() {  # cfg(test) and the module on one line
    printf '%s\n' 'pub fn serve() {}' '#[cfg(test)] mod tests {' '    fn a() {' "$1" '    }' '}' 'pub fn after() {}'
}
t "cfg(test) and mod on one line open the range" ADVISORY \
    "$(verdict same-line src/lib.rs "$(same_line '')" "$(same_line "$RT")")"

echo "bait-test-context: $pass passed, $fail failed"
[ "$fail" -eq 0 ]
