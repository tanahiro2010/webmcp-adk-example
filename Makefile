.PHONY: setup web agent format check

setup:
	./scripts/setup.sh

web:
	./scripts/start-web.sh

agent:
	./scripts/start-agent.sh

format:
	bunx biome format --write public package.json biome.json

check:
	bunx biome check public package.json biome.json
	node --check public/script.js
	node --check public/debug.js
	PYTHONPYCACHEPREFIX=$$(mktemp -d) python -m py_compile $$(find agents tools -name '*.py' | sort)
	bash -n scripts/setup.sh scripts/start-web.sh scripts/start-agent.sh
