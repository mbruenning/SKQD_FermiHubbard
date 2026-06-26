from qiskit import QuantumCircuit
from qiskit import QuantumRegister
from qiskit.circuit.library import PauliEvolutionGate
from qiskit.synthesis import LieTrotter
from qiskit.synthesis import SuzukiTrotter
from qiskit_aer import AerSimulator
from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager

"""
    This script contains various circuit creation methods
"""

# First define function that returns a list of the qubit indices that will be flipped in block ordering format
# This is how we create our initial state in each of the circuit creation functions
def neel(num_orbitals):
    num_sites = num_orbitals // 2
    i = 0
    list = []
    while i < num_sites:
        list.append(i)
        j = i + num_sites + 1
        if j < num_orbitals:
            list.append(j)
        i += 2
    return list


def circuit_creation(hamiltonian,num_sites,evol_method: str,krylov_dim,trotter_steps,total_time,device,token):
    """
        This function uses the PauliEvolutionGate method to generate time evolution circuits and the generate_preset_pass_manager for transpilation
        This function is essentially the bare minimum for generating circuits, so expect high circuit depth and two qubit gate counts when using it
        We can compare more sophisticated circuit creation methods with this one
        For the evol_method argument, type either "SuzukiTrotter" or "LieTrotter"
        For token argument, type either "Free" or "QIC". This will probably need to be changed by the user to use their correct instances
    """

    # Create our initial state
    num_orbitals = num_sites*2
    hf = QuantumCircuit(num_orbitals)
    flips = neel(num_orbitals)
    hf.x(flips)
    qc_state_prep = hf

    # User defines the Suzuki Trotter method (error in 2nd order) or Lie Trotter method (error in 1st order)
    if evol_method == "SuzukiTrotter":
        evol_gate = PauliEvolutionGate(hamiltonian,time=(total_time/trotter_steps),synthesis=SuzukiTrotter(reps=trotter_steps))

    elif evol_method == "LieTrotter":
        evol_gate = PauliEvolutionGate(hamiltonian,time=(total_time/trotter_steps),synthesis=LieTrotter(reps=trotter_steps))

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

    service = token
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