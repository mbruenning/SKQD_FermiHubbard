
"""Build and submit SKQD circuits using the existing functions."""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager
from qiskit_aer import AerSimulator
from qiskit_nature.second_q.mappers import (
    JordanWignerMapper,
    BravyiKitaevMapper,
    ParityMapper,
)

from functions.service_grabber import (
    get_QIC_service, get_free_service, get_integrator_service,
)
from functions.ferm_ham_generator import one_dim_ferm_ham_block
from functions.circuits import (
    circuit_creation, batched_krylov_circuits, AQC_SKQD,
    AQC_SKQD_v2, single_krylov_dim,
)
from functions.initialstate_gen import neel
from functions.execute_jobs import (
    func_sampler, noisy_sim, qesem_hardware, noisy_sim_qesem, QCTRL_sampler,
)


SAMPLER_METHODS = {
    "func_sampler": func_sampler,
    "noisy_sim": noisy_sim,
    "qesem_hardware": qesem_hardware,
    "noisy_sim_qesem": noisy_sim_qesem,
    "QCTRL_sampler": QCTRL_sampler,
}


@dataclass
class SKQDConfig:
    selected_directory: str = "results"
    service_type: str = "QIC"
    backend_name: str = "Phoenix"
    mapper_name: str = "JW"
    method: str = "Regular"
    evolution_method: str = "SuzukiTrotter"
    num_sites: int = 8
    hopping_t: float = 1.0
    interaction_U: float = 4.0
    krylov_dim: int = 30
    trotter_steps: int = 3
    evol_time: float | str = 0.2
    shots: int = 100_000
    two_q_limit: int = 4500
    krylov_dim_step: int = 2
    target_trotter: int = 20
    shallow_trotter: int = 1
    optimization_level: int = 3
    sampler_method: str = "func_sampler"
    count_savefile: bool = False


def _backend(config: SKQDConfig):
    names = {
        "Kingston": "ibm_kingston", "Boston": "ibm_boston",
        "Miami": "ibm_miami", "Phoenix": "ibm_phoenix",
    }
    if config.backend_name == "Aer":
        return AerSimulator(), None
    if config.backend_name not in names:
        raise ValueError(f"Unknown backend {config.backend_name!r}")
    getters = {
        "QIC": get_QIC_service,
        "free": get_free_service,
        "integrator": get_integrator_service,
    }
    if config.service_type not in getters:
        raise ValueError(f"Unknown service type {config.service_type!r}")
    service, check = getters[config.service_type]()
    print(check)
    return service.backend(names[config.backend_name]), service


def _validate(config: SKQDConfig):
    if not isinstance(config.count_savefile, bool):
        raise ValueError("count_savefile must be True or False")
    if config.sampler_method not in SAMPLER_METHODS:
        raise ValueError(
            f"Unknown sampler method {config.sampler_method!r}. "
            f"Choose one of: {', '.join(SAMPLER_METHODS)}"
        )
    if config.method not in {"Regular", "Batch", "AQC", "AQC_v2", "AQC_SKQD"}:
        raise ValueError(f"Unknown method {config.method!r}")
    if config.mapper_name not in {"JW", "BK", "P"}:
        raise ValueError(f"Unknown mapper {config.mapper_name!r}")
    if config.evolution_method not in {"SuzukiTrotter", "LieTrotter"}:
        raise ValueError("evolution_method must be SuzukiTrotter or LieTrotter")
    for name in ("num_sites", "krylov_dim", "trotter_steps", "shots",
                 "krylov_dim_step", "target_trotter", "shallow_trotter"):
        if getattr(config, name) < 1:
            raise ValueError(f"{name} must be positive")
    if config.two_q_limit < 0:
        raise ValueError("two_q_limit cannot be negative")
    if not 0 <= config.optimization_level <= 3:
        raise ValueError("optimization_level must be 0, 1, 2 or 3")


def execute_skqd(config: SKQDConfig):
    """Create Hamiltonian/circuits, submit, and save submission metadata."""
    _validate(config)
    backend, service = _backend(config)
    mapper = {
        "JW": JordanWignerMapper,
        "BK": BravyiKitaevMapper,
        "P": ParityMapper,
    }[config.mapper_name]()

    n = config.num_sites
    fermionic_ham = one_dim_ferm_ham_block(n, config.hopping_t, config.interaction_U)
    qubit_ham = mapper.map(fermionic_ham)
    norm_h = float(np.sum(np.abs(qubit_ham.coeffs)))
    if config.evol_time == "NORM":
        if norm_h == 0:
            raise ValueError("Cannot use NORM when the Hamiltonian coefficient norm is zero")
        dt = float(np.pi / norm_h)
    else:
        dt = float(config.evol_time)

    common = (qubit_ham, n, config.evolution_method)
    method = config.method
    krylov_dims = list(range(1, config.krylov_dim + 1))
    tag = method

    if method == "Regular":
        isa_circuits, initial_state, circuits, tag = circuit_creation(
            *common, config.krylov_dim, config.trotter_steps, dt, backend, service
        )
    elif method == "Batch":
        isa_circuits, initial_state, krylov_dims, tag = batched_krylov_circuits(
            *common, config.krylov_dim, config.krylov_dim_step,
            config.trotter_steps, dt, backend, service
        )
    elif method == "AQC":
        isa_circuits = []
        hf = QuantumCircuit(2 * n)
        hf.x(neel(2 * n))
        initial_state = hf.copy()
        hf.measure_all()
        # Transpile the initial-state circuit to match the target backend.
        pm = generate_preset_pass_manager(
            backend=backend, optimization_level=config.optimization_level
        )
        isa_circuits.append(pm.run(hf))
        for k in range(1, config.krylov_dim):
            result = AQC_SKQD(
                *common, k, config.target_trotter,
                config.shallow_trotter, dt, backend, service
            )
            isa_circuit, initial_state, tag, final_fidelity, iterations = result
            isa_circuits.append(isa_circuit[0])
    elif method == "AQC_v2":
        (isa_circuits, initial_state, tag, fidelity,
         iterations, final_circuit) = AQC_SKQD_v2(
            *common, config.krylov_dim, config.target_trotter,
            config.shallow_trotter, dt, backend, service
        )
    else:  # AQC_SKQD
        (seed_circuits, initial_state, tag, fidelity,
         iterations, final_circuit) = AQC_SKQD_v2(
            *common, 1, config.target_trotter,
            config.shallow_trotter, dt, backend, service
        )
        pm = generate_preset_pass_manager(
            backend=backend, optimization_level=config.optimization_level
        )
        isa_circuits = []
        compress_remaining = False
        for k in range(config.krylov_dim):
            if not compress_remaining:
                circuits, initial_state, tag = single_krylov_dim(
                    *common, k, config.trotter_steps, dt, backend, service
                )
                count = sum(
                    len(instruction.qubits) == 2 for instruction in circuits[0].data
                )
                if count <= config.two_q_limit:
                    isa_circuits.append(circuits[0])
                    continue
                compress_remaining = True
                print(f"2Q gate limit reached at Krylov index {k}; switching to AQC")

            circ = initial_state.copy()
            for _ in range(k):
                circ.compose(final_circuit, inplace=True)
            circ.measure_all()
            isa_circuits.append(pm.run(circ))
        tag = "AQC_SKQD"

    if len(isa_circuits) == 0:
        raise RuntimeError("No circuits were generated")

    print(
        f"Submitting {len(isa_circuits)} circuits to {config.backend_name} "
        f"using {config.sampler_method}"
    )
    sampler = SAMPLER_METHODS[config.sampler_method]
    job = sampler(isa_circuits, shots=config.shots, backend=backend)
    if config.sampler_method == "QCTRL_sampler":
        job_id = job.job_id
    else:
        job_id = job.job_id()
    print(f"Job ID: {job_id}")

    output_path = Path(config.selected_directory) / f"skqd_{job_id}.txt"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    metadata = {
        "job_id": job_id,
        "submitted_at_utc": datetime.now(timezone.utc).isoformat(),
        "backend": config.backend_name,
        "method_tag": tag,
        "evolution_time": dt,
        "num_circuits": len(isa_circuits),
        "settings": asdict(config),
    }
    output_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(f"Saved job metadata to {output_path}")
    if config.count_savefile:
        print("Waiting for job results to save bitstring counts...")
        result = job.result()
        counts_all = [
            result[k].data.meas.get_counts()
            for k in range(len(isa_circuits))
        ]
        counts_path = Path(config.selected_directory) / f"counts_{job_id}"
        counts_path.parent.mkdir(parents=True, exist_ok=True)
        counts_path.write_text(
            json.dumps(counts_all, indent=4), encoding="utf-8"
        )
        print(f"Saved bitstring counts to {counts_path}")

    return job
