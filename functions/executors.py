from qiskit_ibm_runtime import SamplerV2 as Sampler

# Define a function that samples bitstrings from actual hardware
def func_sampler(circuits, shots, backend):
    sampler = Sampler(mode=backend)
    return sampler.run(circuits,shots=shots)