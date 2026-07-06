UV ?= uv
UV_RUN := $(UV) run

.PHONY: setup run run-specialists run-coordinator web agent-web agent format check

setup:
	./scripts/setup.sh

run:
	@set -e; \
	trap 'for job in $$(jobs -p); do kill "$$job" 2>/dev/null || true; done' INT TERM EXIT; \
	$(MAKE) --no-print-directory web & \
	$(MAKE) --no-print-directory run-specialists & \
	$(MAKE) --no-print-directory run-coordinator & \
	$(MAKE) --no-print-directory agent-web & \
	echo "Web, specialist A2A agents, coordinator, and ADK Web are starting."; \
	wait

run-specialists:
	@set -e; \
	trap 'kill 0' INT TERM EXIT; \
	PYTHONPATH=. $(UV_RUN) uvicorn agents.seat_finder.agent:app --host 0.0.0.0 --port 8101 & \
	PYTHONPATH=. $(UV_RUN) uvicorn agents.reservation.agent:app --host 0.0.0.0 --port 8102 & \
	PYTHONPATH=. $(UV_RUN) uvicorn agents.explanation.agent:app --host 0.0.0.0 --port 8103 & \
	echo "Specialist A2A agents are running on ports 8101-8103."; \
	wait

run-coordinator:
	PYTHONPATH=. $(UV_RUN) uvicorn agents.coordinator.agent:app --host 0.0.0.0 --port 8100

web:
	./scripts/start-web.sh

agent: run

agent-web:
	./scripts/start-agent.sh

format:
	bunx biome format --write public package.json biome.json

check:
	bunx biome check public package.json biome.json
	node --check public/script.js
	node --check public/debug.js
	PYTHONPYCACHEPREFIX=$$(mktemp -d) python -m py_compile $$(find agents tools -name '*.py' | sort)
	bash -n scripts/setup.sh scripts/start-web.sh scripts/start-agent.sh
