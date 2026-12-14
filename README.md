# Berkeley Algorithm with Node & Message Failures

Distributed clock synchronization simulation implementing the **Berkeley Algorithm** over **UDP**, extended with **temporary/permanent node failures**, **leader election (time server replacement)**, and **simulated message loss**.

---

## Team Roles & Handoff Order

Execution order: **`1 -> 2 -> 3 -> 4 -> 1`**

| Phase | Person | Deadline | Owned Modules & Responsibilities |
| :--- | :--- | :--- | :--- |
| **1 (Setup)** | **Aditya** (Person 1) | 11.12 | `main.py`, `config.py`, repository scaffold, shared contracts, `README.md` |
| **2** | **Joel** (Person 2) | 17/18.12 | `algorithm/clock.py`, `algorithm/berkeley.py`, `algorithm/synchronization.py` — local clocks, drift, Berkeley differences & corrections |
| **3** | **Shreedhar** (Person 3) | 17/18.12 | `failures/node_failures.py`, `failures/failure_config.py` — random temporary/permanent node failures, recovery, leader election |
| **4** | **Paavo** (Person 4) | 20.12 | `failures/message_failures.py`, `network/server.py`, `network/client.py`, `network/communication.py` — UDP communication, 5% outgoing loss simulation, timeouts |
| **5 (Testing & Metrics)** | **Aditya** (Person 1) | — | `testing/*`, `measurements/*` — unit/system tests, synchronization accuracy, recovery time, message overhead, execution time |

---

## Repository Structure

```text
berkeley-algorithm---failures/
├── main.py                         # CLI entry point and cluster orchestrator (Person 1)
├── config.py                       # Shared dataclasses, defaults, and MessageType enum (Person 1)
├── requirements.txt                # Minimal dependencies (stdlib runtime; pytest for testing)
├── README.md
│
├── algorithm/                      # Person 2 (Joel)
│   ├── __init__.py
│   ├── berkeley.py                 # Berkeley offset averaging & correction calculation
│   ├── clock.py                    # LocalClock with initial skew and linear clock drift
│   └── synchronization.py          # Synchronizer coordinating sync rounds across nodes
│
├── failures/                       # Person 3 (Shreedhar) & Person 4 (Paavo)
│   ├── __init__.py
│   ├── failure_config.py           # NodeStatus enum & NodeFailureState (Person 3)
│   ├── node_failures.py            # NodeFailureManager: crashes, recovery, leader election (Person 3)
│   └── message_failures.py         # MessageFailureSimulator: outgoing loss & delay (Person 4)
│
├── network/                        # Person 4 (Paavo)
│   ├── __init__.py
│   ├── communication.py            # Message dataclass & JSON serialization
│   ├── server.py                   # UDPServer listener thread
│   └── client.py                   # UDPClient routing every outgoing packet through failure sim
│
├── testing/                        # Person 1 (Aditya - Phase 2)
│   ├── __init__.py
│   ├── test_algorithm.py
│   ├── test_node_failures.py
│   ├── test_message_failures.py
│   └── test_full_system.py
│
└── measurements/                   # Person 1 (Aditya - Phase 2)
    ├── __init__.py
    ├── time_measurements.py        # Clock spread, sync latency, recovery time
    ├── message_counter.py          # Sent, received, and dropped message counts
    └── results/                    # Exported CSV/JSON benchmark outputs
```

---

## Quickstart

### Prerequisites
- Python **3.10+** (tested on Python 3.12; runtime uses only the Python standard library)
- Optional: `pytest` (`pip install -r requirements.txt`)

### Check Configuration
Verify the generated cluster topology, ports, initial offsets, and drift rates:

```bash
python main.py --check-config
```

### Run Simulation
```bash
python main.py --nodes 5 --rounds 10 --interval 2.0 --seed 42
```

Enable failure flags once Phases 3 & 4 are implemented:
```bash
python main.py --nodes 5 --rounds 10 --node-failures --node-failure-prob 0.05 --message-failures --loss-rate 0.05
```

### Run Tests
```bash
python -m unittest discover -s testing -v
```
*(Or `pytest` if installed.)*

---

## Handoff Guide & Module Contracts

All shared settings live in [`config.py`](config.py). Avoid duplicating ports, timeouts, or failure probabilities inside individual modules—read them from `SimulationConfig`.

### For Person 2 — Joel (`algorithm/`)
- **`algorithm/clock.py` (`LocalClock`)**:
  - Track elapsed real time via `time.monotonic()` and advance the simulated clock with `drift_rate` (`real_elapsed * (1.0 + drift_rate)`).
  - Implement thread-safe `get_time() -> float`, `adjust(offset_sec: float) -> None`, and `set_time(target_time_sec: float) -> None`.
- **`algorithm/berkeley.py` (`BerkeleyAlgorithm`)**:
  - Implement `compute_adjustments(leader_id: int, leader_time: float, peer_times: dict[int, float]) -> dict[int, float]`.
  - Calculate differences relative to `leader_time`, optionally filter outliers beyond `max_acceptable_offset_sec`, compute the fault-tolerant average, and return per-node adjustments (including `leader_id`).
- **`algorithm/synchronization.py` (`Synchronizer`)**:
  - Implement `run_round(round_id: int)` and `run()`.
  - Start with direct/in-process clock calls if UDP isn't wired yet, while keeping clean hooks so Person 3 (`node_failure_manager`) and Person 4 (`udp_client`, `servers`) plug in seamlessly.

### For Person 3 — Shreedhar (`failures/node_failures.py`, `failures/failure_config.py`)
- Simulate random **temporary** and **permanent** node failures using `config.failures` (`node_failure_prob`, `permanent_failure_ratio`, `temp_failure_min_sec`, `temp_failure_max_sec`).
- Implement `maybe_fail_nodes() -> list[int]` and `recover_due_nodes() -> list[int]` so temporarily failed nodes come back online after their outage window.
- Implement `elect_new_leader() -> int` (e.g., Bully algorithm selecting the highest-ID `ALIVE` node) whenever the current time server fails.
- Standard election/liveness message types are already defined in `config.MessageType`: `HEARTBEAT`, `HEARTBEAT_ACK`, `ELECTION`, `ELECTION_OK`, `COORDINATOR`.

### For Person 4 — Paavo (`network/`, `failures/message_failures.py`)
- **`network/communication.py`**: `Message` JSON envelope (`msg_type`, `sender_id`, `target_id`, `payload`, `timestamp`, `round_id`) is ready with `to_bytes()` / `from_bytes()`.
- **`failures/message_failures.py` (`MessageFailureSimulator`)**:
  - Implement `should_drop()` and `apply(payload: bytes) -> bytes | None` using `loss_prob` (default `0.05` = 5%).
- **`network/client.py` (`UDPClient`)**:
  - **Every outgoing UDP message must pass through `failure_simulator.apply(...)` before `socket.sendto(...)`.**
  - Handle `socket.timeout` (`timeout_sec`) and retries (`max_retries`).
- **`network/server.py` (`UDPServer`)**:
  - Bind a UDP socket on `(host, port)`, run a background listener thread, decode incoming `Message` objects, and invoke `on_message(message, addr)`.

### For Person 1 (Phase 2) — Aditya (`testing/`, `measurements/`)
- Complete unit tests in `testing/test_algorithm.py`, `testing/test_node_failures.py`, `testing/test_message_failures.py`, and end-to-end tests in `testing/test_full_system.py`.
- Implement metric recording & JSON/CSV export in `measurements/time_measurements.py` and `measurements/message_counter.py`, saving outputs to `measurements/results/`.

---

## Git Workflow for the Team

1. Always pull the latest `main` before starting your phase:
   ```bash
   git pull origin main
   ```
2. Work on a branch named after your phase/feature (e.g., `feat/berkeley-algorithm`, `feat/node-failures`, `feat/udp-network`, `feat/tests-measurements`), then open a PR or merge into `main`.
3. Run `python -m unittest discover -s testing -v` and `python main.py --check-config` before pushing to verify nothing broke.
