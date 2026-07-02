from qiskit import QuantumCircuit
from qiskit import QuantumRegister
from qiskit.circuit.library import PauliEvolutionGate
from qiskit.synthesis import LieTrotter
from qiskit.synthesis import SuzukiTrotter
from qiskit_aer import AerSimulator
from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager
from qiskit_addon_utils.problem_generators import generate_time_evolution_circuit
from qiskit_addon_aqc_tensor.simulation.quimb import QuimbSimulator
from qiskit_addon_aqc_tensor.simulation import tensornetwork_from_circuit
from qiskit_addon_aqc_tensor import generate_ansatz_from_circuit
from qiskit_addon_aqc_tensor.objective import MaximizeStateFidelity
import quimb.tensor
from scipy.optimize import minimize
from functools import partial
from initialstate_gen import *

"""
    This script contains various circuit creation methods. Each function returns the transpiled circuits and the initial state
"""


def circuit_creation(hamiltonian,num_sites,evol_method: str,krylov_dim,trotter_steps,dt,device,service):
    """
        This function uses the PauliEvolutionGate method to generate time evolution circuits and the generate_preset_pass_manager for transpilation
        This function is essentially the bare minimum for generating circuits, so expect high circuit depth and two qubit gate counts when using it
        We can compare more sophisticated circuit creation methods with this one
        For the evol_method argument, type either "SuzukiTrotter" or "LieTrotter"
    """

    # Create the initial state
    num_orbitals = num_sites*2
    hf = QuantumCircuit(num_orbitals)
    flips = neel(num_orbitals)
    hf.x(flips)
    qc_state_prep = hf

    # User defines the Suzuki Trotter method (error in 2nd order) or Lie Trotter method (error in 1st order)
    if evol_method == "SuzukiTrotter":
        evol_gate = PauliEvolutionGate(hamiltonian,time=(dt*trotter_steps),synthesis=SuzukiTrotter(reps=trotter_steps))

    elif evol_method == "LieTrotter":
        evol_gate = PauliEvolutionGate(hamiltonian,time=(dt*trotter_steps),synthesis=LieTrotter(reps=trotter_steps))

    else:
        raise ValueError(f"Unknown evol_method: {evol_method}")


    register = QuantumRegister(num_sites*2)
    circuit = QuantumCircuit(register)
    circuit.append(evol_gate,qargs=register)

    circuits = []
    for i in range(krylov_dim):
        circ = qc_state_prep.copy()
        for j in range(i):
            circ.compose(circuit,inplace=True)
        circ.measure_all()
        circuits.append(circ)

    if len(circuits) != (krylov_dim):
        raise ValueError(f"Expected {krylov_dim} circuits, but got {len(circuits)}")
    for i, circ in enumerate(circuits):
        print(f"Circuit {i+1} depth: {circ.depth()}, qubits: {circ.num_qubits}")
    print("Circuit construction for check passed: All circuits generated with increasing evolution steps.")

    backend = device

    # Transpile the circuits for a specific backend
    pm = generate_preset_pass_manager(backend=backend,optimization_level=3)
    isa_circuits = pm.run(circuits)

    # Check: Verify transpilation
    if len(isa_circuits) != krylov_dim:
        raise ValueError(f"Transpilation failed: Expected {krylov_dim} circuits, got {len(isa_circuits)}")
    for i, isa_circ in enumerate(isa_circuits):
        print(f"Transpiled circuit {i+1} depth: {isa_circ.depth()}, qubits: {isa_circ.num_qubits}")
    print(f"Transpilation check passed: Circuits optimized for {backend.name}")

    return isa_circuits,qc_state_prep


# This function uses the Approximate Quantum Compilation (AQC) method for compressing time evolution circuits. It returns the transpiled circuits
def AQC_circuits(hamiltonian,num_sites,evol_method: str,krylov_dim,target_trotter,shallow_trotter,dt,device,service):

    if evol_method == "SuzukiTrotter":
        # Define two time evolution circuits, one that is extremely shallow (low trotter steps) and one that is extremely deep (high trotter steps)
        target_circuit = generate_time_evolution_circuit(hamiltonian,synthesis=SuzukiTrotter(reps=target_trotter),time=(dt*shallow_trotter)) # Time should be same for both circuits
        good_circuit = generate_time_evolution_circuit(hamiltonian,synthesis=SuzukiTrotter(reps=shallow_trotter),time=(dt*shallow_trotter))
    else:
        print("Invalid string for evol_method argument")

    # Configure the MPS simulator
    simulator_settings = QuimbSimulator(partial(quimb.tensor.CircuitMPS, cutoff=1e-8),autodiff_backend="jax",) # Tutorial has "max_bond=100" argument leave as default for now 

    # Simulate target circuit as a matrix product state
    target_mps = tensornetwork_from_circuit(target_circuit, simulator_settings)

    # Generate ansatz and initial parameters from the shallow circuit
    ansatz, initial_parameters = generate_ansatz_from_circuit(good_circuit, qubits_initially_zero=True)
    print(f"Target circuit depth: {target_circuit.depth()}")
    print(f"Ansatz circuit depth: {ansatz.depth()}, with {len(initial_parameters)} parameters")

    # Optimize ansatz parameters against the target MPS
    objective = MaximizeStateFidelity(target_mps, ansatz, simulator_settings)

    result = minimize(objective.loss_function,initial_parameters,method="L-BFGS-B",jac=True,options={"maxiter": 100},)

    aqc_final_parameters = result.x

    final_circuit = ansatz.assign_parameters(aqc_final_parameters)

    print(f"\nFinal fidelity: {1 - result.fun:.8f}")
    print(f"Compressed circuit depth: {ansatz.assign_parameters(result.x).depth()}")

    # Create the initial state
    num_orbitals = num_sites*2
    hf = QuantumCircuit(num_orbitals)
    flips = neel(num_orbitals)
    hf.x(flips)
    qc_state_prep = hf

    register = QuantumRegister(num_sites*2)
    circuit = QuantumCircuit(register)
    circuit.append(final_circuit,qargs=register)

    circuits = []
    for i in range(krylov_dim):
        circ = qc_state_prep.copy()
        for j in range(i):
            circ.compose(circuit,inplace=True)
        circ.measure_all()
        circuits.append(circ)

    if len(circuits) != (krylov_dim):
        raise ValueError(f"FOR AQC: Expected {krylov_dim} circuits, but got {len(circuits)}")
    for i, circ in enumerate(circuits):
        print(f"Commpressed circuit {i+1} depth: {circ.depth()}, qubits: {circ.num_qubits}")
    print("Circuit construction with AQC for check passed: All circuits generated with increasing evolution steps.")

    backend = device

    # Transpile the circuits for a specific backend
    pm = generate_preset_pass_manager(backend=backend,optimization_level=3)
    isa_circuits = pm.run(circuits)

    # Check: Verify transpilation
    if len(isa_circuits) != krylov_dim:
        raise ValueError(f"Compressed circuit transpilation failed: Expected {krylov_dim} circuits, got {len(isa_circuits)}")
    for i, isa_circ in enumerate(isa_circuits):
        print(f"Transpiled circuit with AQC compression {i+1} depth: {isa_circ.depth()}, qubits: {isa_circ.num_qubits}")
    print(f"Transpilation check passed: Compressed circuits optimized for {backend.name}")

    return isa_circuits, qc_state_prep