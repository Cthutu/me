set dotenv-load
set positional-arguments

nerd := env("NERD", "nerd")
exe := if os_family() == "windows" { ".exe" } else { "" }

alias b := build
alias r := run
alias rel := release
alias c := check
alias t := test
alias tt := test-terminal
alias ta := test-all
alias f := format

default:
    just --list

build:
    mkdir -p _bin
    {{nerd}} build main.n -o _bin/me{{exe}} -j 16

run *args: build
    _bin/me{{exe}} "$@"

release:
    mkdir -p _bin
    {{nerd}} build --release main.n -o _bin/me-release{{exe}} -j 16

install: release
    python3 build/install.py _bin/me-release{{exe}}

check:
    {{nerd}} check main.n

test:
    {{nerd}} test main.n

test-terminal: build
    python3 build/test_terminal.py --binary _bin/me{{exe}}

test-all: test test-terminal

format:
    python3 build/format.py --nerd {{nerd}}

unicode:
    python3 build/fetch_unicode.py
    python3 build/generate_unicode.py
    {{nerd}} format src/unicode_data.n
    {{nerd}} format src/characters.n

clean:
    rm -rf _bin _obj _tmp
