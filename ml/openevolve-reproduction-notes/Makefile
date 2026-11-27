.DEFAULT_GOAL := help

.PHONY: help build run test clean

help:
	@printf 'Targets: build, run, test, clean\n'

build:
	@./test.sh

run:
	@printf 'open-evolve-reproduction-notes.md\n'
	@cat open-evolve-reproduction-notes.md

test:
	@./test.sh

clean:
	@rm -f tests/*.log tests/*.tmp tests/*.snapshot
