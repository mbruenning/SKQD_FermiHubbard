import json
from qiskit_ibm_catalog import QiskitFunctionsCatalog
from qiskit_ibm_runtime import SamplerV2 as Sampler

"""
    Script containing different functions for executing jobs on different simulators and hardware
    Some include noise models on the simulator and some include error reduction methods
"""

# Use for hardware or noise-less AerSimulator calculations
def func_sampler(circuits, shots, backend):
    sampler = Sampler(mode=backend)
    return sampler.run(circuits,shots=shots)

# Use for an  AerSimulator calculation with noise from the target backend
def noisy_sim(circuits,shots,backend):
    noise_model = NoiseModel.from_backend(backend) # Call the noise model from a target backend
    backend_sim = AerSimulator(noise_model=noise_model) # Configure the simulator
    sampler_sim = BackendSamplerV2(backend=backend_sim) # Define the sampler
    return sampler_sim.run(circuits,shots=shots)

# Incorporates error suppression and readout error mitigation on a real backend
def qesem_hardware(circuits,shots,backend):
    with open("apikey.json", "r") as f:
        data = json.load(f)
    
    QIC_token = data["apikey"] # Must use premium account for QESEM access

    catalog = QiskitFunctionsCatalog(
        token=QIC_token,
        channel="ibm_quantum_platform",
        instance="crn:v1:bluemix:public:quantum-computing:us-east:a/3fd1683bdb2f4bd7b5a9c16264e9531f:79fb3847-fb24-4992-9b85-7c386b888187::"
    )
    catalog.list()
    # load the function
    qesem_function = catalog.load("qedma/qesem")

    qes_job = qesem_function.run(
        primitive="sampler",
        pubs=[(circuits, (), 1000)],
        backend_name=backend.name,
        options={
            "error_suppression_only": True,
            "readout_error_mitigation": True,
        },
    )
    return qes_job

# Uses QESEM error reduction on the AerSimulator with noise from a target backend
def noisy_sim_qesem(circuits,shots,backend):
    noise_model = NoiseModel.from_backend(backend) # Call the noise model from a target backend
    backend_sim = AerSimulator(noise_model=noise_model) # Configure the simulator
    with open("apikey.json", "r") as f:
        data = json.load(f)
    
    QIC_token = data["apikey"] # Must use premium account for QESEM access

    catalog = QiskitFunctionsCatalog(
        token=QIC_token,
        channel="ibm_quantum_platform",
        instance="crn:v1:bluemix:public:quantum-computing:us-east:a/3fd1683bdb2f4bd7b5a9c16264e9531f:79fb3847-fb24-4992-9b85-7c386b888187::"
    )
    
    # load the function
    qesem_function = catalog.load("qedma/qesem")

    qes_job = qesem_function.run(
        primitive="sampler",
        pubs=[(circuits, (), 1000)],
        backend_name=backend.name,
        options={
            "error_suppression_only": True,
            "readout_error_mitigation": True,
        },
    )
    return qes_job

    # Define a function that samples bitstrings from actual hardware
def QCTRL_sampler(circuits, shots, backend):

    with open("apikey.json", "r") as f:
        data = json.load(f)
    
    QIC_token = data["apikey"] # Must use premium account for QESEM access

    catalog = QiskitFunctionsCatalog(
        token=QIC_token,
        channel="ibm_quantum_platform",
        instance="crn:v1:bluemix:public:quantum-computing:us-east:a/3fd1683bdb2f4bd7b5a9c16264e9531f:79fb3847-fb24-4992-9b85-7c386b888187::"
    )
    perf_mgmt = catalog.load("q-ctrl/performance-management")
    sampler_pubs = []
    for i in circuits:
        current_pub = (i,)
        sampler_pubs.append(current_pub)
    qtrl_sampler_job = perf_mgmt.run(
        primitive="sampler",
        pubs = sampler_pubs,
        backend_name=backend.name,
        options={"default_shots":shots},
    )
    return qtrl_sampler_job