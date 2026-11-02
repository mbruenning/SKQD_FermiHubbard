
"""Edit this file to configure and submit one SKQD job."""
from SKQD_executor import SKQDConfig, execute_skqd

config = SKQDConfig(
    # Output
    selected_filename="results/skqd_job.json",

    # IBM account
    service_type="QIC",
    # Choose the backend
    backend_name="Aer",  # Aer, Kingston, Boston, Miami, Phoenix
    # Choose the Hamiltonian mapping procedure
    mapper_name="JW",        # JW, BK, P

    # Circuit construction: Regular, Batch, AQC, AQC_v2, AQC_SKQD
    method="Regular",
    evolution_method="SuzukiTrotter",  # or "LieTrotter"

    # Fermi-Hubbard Hamiltonian
    num_sites=4,
    hopping_t=1.0,
    interaction_U=4.0,

    # Krylov/time evolution
    krylov_dim=10,
    trotter_steps=3,
    evol_time=0.2,           # float or "NORM"
    shots=1_000,
    optimization_level=3,

    # Method-specific settings
    two_q_limit=4500,       # AQC_SKQD only
    krylov_dim_step=2,      # Batch only
    target_trotter=20,      # AQC, AQC_v2, AQC_SKQD
    shallow_trotter=1,      # AQC, AQC_v2, AQC_SKQD
)

if __name__ == "__main__":
    execute_skqd(config)
