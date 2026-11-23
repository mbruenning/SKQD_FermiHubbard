
"""Edit this file to configure and submit one SKQD job."""
from SKQD_executor import SKQDConfig, execute_skqd

config = SKQDConfig(
    # Metadata is saved to {selected_directory}/skqd_{job_id}.txt
    selected_directory="QCTRL_6site_tests",

    # True: wait for results and save counts to the selected directory as counts_{job_id}.txt
    # False: submit without waiting for results or saving counts.
    # If you are using the simulator, you want this set to True. Otherwise there will be no way to collect your data
    count_savefile=False,

    # IBM account. Type "free" or "QIC". Follow directions in the README to set up your own service
    service_type="QIC",

    # Choose the backend
    backend_name="Boston",  # Supported backends: Aer (simulator), Kingston, Boston, Miami, Phoenix

    # Choose the Hamiltonian mapping procedure
    mapper_name="JW", # JW (Jordan Wigner), BK (Bravyi-Kitaev), P (Parity)

    # Circuit construction: Regular, Batch, AQC, AQC_v2, AQC_SKQD
    # The above functions can be found in the circuits.py file
    method="Regular",
    optimization_level=3,

    # Trotter approximation
    evolution_method="SuzukiTrotter",  # or "LieTrotter". Some circuit creation methods only support SuzukiTrotter at the moment

    # Sampler execution function from functions/execute_jobs.py:
    # func_sampler, noisy_sim, qesem_hardware, noisy_sim_qesem, QCTRL_sampler
    # You need a premium account with access to the appropriate Qiskit Function to use QESEM or QCTRL samplers
    sampler_method="QCTRL_sampler",

    # Hamiltonian parameters
    num_sites=6,
    hopping_t=1.0,
    interaction_U=4.0,

    # Additional algorithm settings
    krylov_dim=15,
    trotter_steps=3,
    evol_time=1.0,           # float or "NORM". "NORM" uses pi/||H|| as the evolution time
    shots=5000,
    
    # Method-specific settings
    two_q_limit=4500,       # AQC_SKQD only
    krylov_dim_step=2,      # Batch only
    target_trotter=20,      # AQC, AQC_v2, AQC_SKQD
    shallow_trotter=1,      # AQC, AQC_v2, AQC_SKQD
)

if __name__ == "__main__":#
    execute_skqd(config)
