
"""Edit this file to configure and submit one SKQD job."""
from SKQD_executor import SKQDConfig, execute_skqd

config = SKQDConfig(
    # Metadata is saved to {selected_directory}/skqd_{job_id}.txt
    selected_directory="timestep_6sites",

    # True: wait for results and save counts to the selected directory as counts_{job_id}.txt
    # False: submit without waiting for results or saving counts.
    count_savefile=True,

    # IBM account
    service_type="QIC",

    # Choose the backend
    backend_name="Aer",  # Aer, Kingston, Boston, Miami, Phoenix

    # Choose the Hamiltonian mapping procedure
    mapper_name="JW", # JW, BK, P

    # Circuit construction: Regular, Batch, AQC, AQC_v2, AQC_SKQD
    method="Regular",

    # Trotter approximation
    evolution_method="SuzukiTrotter",  # or "LieTrotter"

    # Sampler execution function from functions/execute_jobs.py:
    # func_sampler, noisy_sim, qesem_hardware, noisy_sim_qesem, QCTRL_sampler
    sampler_method="func_sampler",

    # Hamiltonian parameters
    num_sites=6,
    hopping_t=1.0,
    interaction_U=4.0,

    # Krylov/time evolution
    krylov_dim=15,
    trotter_steps=3,
    evol_time=1.1,           # float or "NORM"
    shots=5_000,
    optimization_level=3,

    # Method-specific settings
    two_q_limit=4500,       # AQC_SKQD only
    krylov_dim_step=2,      # Batch only
    target_trotter=20,      # AQC, AQC_v2, AQC_SKQD
    shallow_trotter=1,      # AQC, AQC_v2, AQC_SKQD
)

if __name__ == "__main__":
    execute_skqd(config)
