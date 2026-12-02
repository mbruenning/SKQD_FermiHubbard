from pdb import pm

from qiskit import QuantumCircuit
from qiskit import transpile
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
from scipy.optimize import minimize, OptimizeResult
from functools import partial
from qiskit_addon_aqc_tensor.simulation import compute_overlap
import datetime
from .initialstate_gen import *
from qiskit import qpy
from qiskit.quantum_info import Statevector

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
        evol_gate = generate_time_evolution_circuit(hamiltonian, synthesis=SuzukiTrotter(order=2, reps=trotter_steps), time=dt)
        #evol_gate = PauliEvolutionGate(hamiltonian,time=(dt),synthesis=SuzukiTrotter(reps=trotter_steps))

    elif evol_method == "LieTrotter":
        evol_gate = generate_time_evolution_circuit(hamiltonian, synthesis=LieTrotter(order=2, reps=trotter_steps), time=dt)
        #evol_gate = PauliEvolutionGate(hamiltonian,time=(dt),synthesis=LieTrotter(reps=trotter_steps))
        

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

    tag = "BASE"

    return isa_circuits,qc_state_prep,circuits,tag

def circuit_creation_sim(hamiltonian,num_sites,evol_method: str,krylov_dim,trotter_steps,dt,device,service):
    """
        Same as the circuit_creation function but this uses a different function to transpile the circuits
        It is supposed to make the circuits less complicated than the preset pass manager transpiler
    """

    # Create the initial state
    num_orbitals = num_sites*2
    hf = QuantumCircuit(num_orbitals)
    flips = neel(num_orbitals)
    hf.x(flips)
    qc_state_prep = hf

    # User defines the Suzuki Trotter method (error in 2nd order) or Lie Trotter method (error in 1st order)
    if evol_method == "SuzukiTrotter":
        evol_gate = generate_time_evolution_circuit(hamiltonian, synthesis=SuzukiTrotter(order=2, reps=trotter_steps), time=dt)

    elif evol_method == "LieTrotter":
        evol_gate = generate_time_evolution_circuit(hamiltonian, synthesis=LieTrotter(order=2, reps=trotter_steps), time=dt)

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
    isa_circuits = transpile(circuits,backend=backend,optimization_level=3)

    # Check: Verify transpilation
    if len(isa_circuits) != krylov_dim:
        raise ValueError(f"Transpilation failed: Expected {krylov_dim} circuits, got {len(isa_circuits)}")
    for i, isa_circ in enumerate(isa_circuits):
        print(f"Transpiled circuit {i+1} depth: {isa_circ.depth()}, qubits: {isa_circ.num_qubits}")
    print(f"Transpilation check passed: Circuits optimized for {backend.name}")

    tag = "SIM"

    return isa_circuits,qc_state_prep,tag


def single_krylov_dim(hamiltonian,num_sites,evol_method: str,krylov_dim,trotter_steps,dt,device,service):
    """
        This function creates a single circuit at the given Krylov dimension
    """

    # Create the initial state
    num_orbitals = num_sites*2
    hf = QuantumCircuit(num_orbitals)
    flips = neel(num_orbitals)
    hf.x(flips)
    qc_state_prep = hf

    # User defines the Suzuki Trotter method (error in 2nd order) or Lie Trotter method (error in 1st order)
    if evol_method == "SuzukiTrotter":
        evol_gate = generate_time_evolution_circuit(hamiltonian, synthesis=SuzukiTrotter(order=2, reps=trotter_steps), time=dt)

    elif evol_method == "LieTrotter":
        evol_gate = generate_time_evolution_circuit(hamiltonian, synthesis=LieTrotter(order=2, reps=trotter_steps), time=dt)

    else:
        raise ValueError(f"Unknown evol_method: {evol_method}")


    register = QuantumRegister(num_sites*2)
    circuit = QuantumCircuit(register)
    circuit.append(evol_gate,qargs=register)

    circuits = []
    circ = qc_state_prep.copy()
    for j in range(krylov_dim):
        circ.compose(circuit,inplace=True)
    circ.measure_all()
    circuits.append(circ)

    """
    if len(circuits) != (krylov_dim):
        raise ValueError(f"Expected {krylov_dim} circuits, but got {len(circuits)}")
    for i, circ in enumerate(circuits):
        print(f"Circuit {i+1} depth: {circ.depth()}, qubits: {circ.num_qubits}")
    print("Circuit construction for check passed: All circuits generated with increasing evolution steps.")
    """
    backend = device

    # Transpile the circuits for a specific backend
    pm = generate_preset_pass_manager(backend=backend,optimization_level=3)
    isa_circuits = pm.run(circuits)
    
    """
    # Check: Verify transpilation
    if len(isa_circuits) != krylov_dim:
        raise ValueError(f"Transpilation failed: Expected {krylov_dim} circuits, got {len(isa_circuits)}")
    for i, isa_circ in enumerate(isa_circuits):
        print(f"Transpiled circuit {i+1} depth: {isa_circ.depth()}, qubits: {isa_circ.num_qubits}")
    print(f"Transpilation check passed: Circuits optimized for {backend.name}")
    """
    
    tag = "Single"
    
    return isa_circuits,qc_state_prep,tag

def batched_krylov_circuits(hamiltonian,num_sites,evol_method: str,krylov_dim,krylov_dim_step,trotter_steps,dt,device,service):
    
    # Create the initial state
    num_orbitals = num_sites*2
    hf = QuantumCircuit(num_orbitals)
    flips = neel(num_orbitals)
    hf.x(flips)
    qc_state_prep = hf

    # User defines the Suzuki Trotter method (error in 2nd order) or Lie Trotter method (error in 1st order)
    if evol_method == "SuzukiTrotter":
        evol_gate = generate_time_evolution_circuit(hamiltonian, synthesis=SuzukiTrotter(order=2, reps=trotter_steps), time=dt)
        #evol_gate = PauliEvolutionGate(hamiltonian,time=(dt),synthesis=SuzukiTrotter(reps=trotter_steps))

    elif evol_method == "LieTrotter":
        evol_gate = generate_time_evolution_circuit(hamiltonian, synthesis=LieTrotter(order=2, reps=trotter_steps), time=dt)
        #evol_gate = PauliEvolutionGate(hamiltonian,time=(dt),synthesis=LieTrotter(reps=trotter_steps))
    else:
        raise ValueError(f"Unknown evol_method: {evol_method}")


    register = QuantumRegister(num_sites*2)
    circuit = QuantumCircuit(register)
    circuit.append(evol_gate,qargs=register)
    
    batched_krylov_dims = []
    i = 1
    while i < (krylov_dim+1):
        batched_krylov_dims.append(i)
        i += krylov_dim_step

    circuits = []
    for i in batched_krylov_dims:
        circ = qc_state_prep.copy()
        for j in range(i):
            circ.compose(circuit,inplace=True)
        circ.measure_all()
        circuits.append(circ)

    backend = device

    # Transpile the circuits for a specific backend
    pm = generate_preset_pass_manager(backend=backend,optimization_level=3)
    isa_circuits = pm.run(circuits)

    tag = "BATCH"
    
    return isa_circuits,qc_state_prep,batched_krylov_dims,tag

# "Parallel" method
# Returns a single transpiled circuit at the given Krylov dimension. If krylov_dim = 10, this function returns U^10 acting on the initial state
# Helpful tutorial: https://quantum.cloud.ibm.com/docs/en/tutorials/approximate-quantum-compilation-for-time-evolution
def AQC_SKQD(hamiltonian,num_sites,evol_method: str,krylov_dim,target_trotter,shallow_trotter,dt,device,service):

    # I want the total evolution time to be equal to dt. So the baseline circuit should have evolution time dt. The AQC circuit has 3/4 of dt, and the subsequent circuit has 1/4 of dt
    time = dt / 4
    aqc_evolution_time = time * 3
    subsequent_evolution_time = time

    total_evolution_time = dt

    
    # Create the initial state
    num_orbitals = num_sites*2
    hf = QuantumCircuit(num_orbitals)
    flips = neel(num_orbitals)
    hf.x(flips)
    qc_state_prep = hf
    

    #hf = QuantumCircuit(16)
    #hf.x([0, 1, 2, 3, 12, 13, 14, 15])  # q0=up0, q1=up1, q2=up2, q3=up3, q12=down4, q13=down5, q14=down6, q15=down7
    #qc_state_prep = hf
    
    if evol_method == "SuzukiTrotter":
        # Define two time evolution circuits, one that is extremely shallow (low trotter steps) and one that is extremely deep (high trotter steps)
        target_circuit = qc_state_prep.copy()
        for k in range(krylov_dim):
            target_circuit.compose(
                generate_time_evolution_circuit(hamiltonian,synthesis=SuzukiTrotter(order=2,reps=target_trotter),time=(aqc_evolution_time))
                ,inplace=True) # Time should be same for both circuits
            
        good_circuit = qc_state_prep.copy()
        for k in range(krylov_dim):  
            good_circuit.compose(
                generate_time_evolution_circuit(hamiltonian,synthesis=SuzukiTrotter(order=2,reps=shallow_trotter),time=(aqc_evolution_time)),
                inplace=True)

        subsequent_num_trotter_steps = 1
        subsequent_circuit = generate_time_evolution_circuit(
                    hamiltonian,
                    synthesis=SuzukiTrotter(order=2,reps=subsequent_num_trotter_steps),
                    time=subsequent_evolution_time)
        
        for k in range(krylov_dim-1):
            subsequent_circuit.compose(
                generate_time_evolution_circuit(
                hamiltonian,
                synthesis=SuzukiTrotter(order=2,reps=subsequent_num_trotter_steps),
                time=subsequent_evolution_time),
                inplace=True)

    else:
        print("Invalid string for evol_method argument")

    aqc_ansatz, aqc_initial_parameters = generate_ansatz_from_circuit(good_circuit)
    
    print("Number of sites:", num_sites)
    print("Krylov dimension:", krylov_dim)
    print("Target Trotter steps:", target_trotter)
    print("Shallow Trotter steps:", shallow_trotter)

    print(
        "Target 2Q depth:",
        target_circuit.depth(
            lambda x: x.operation.num_qubits == 2
        ),
    )

    print(
        "Good-circuit 2Q depth:",
        good_circuit.depth(
            lambda x: x.operation.num_qubits == 2
        ),
    )

    print(
        "Ansatz 2Q depth:",
        aqc_ansatz.depth(
            lambda x: x.operation.num_qubits == 2
        ),
    )

    print("Number of AQC parameters:", len(aqc_initial_parameters))

    simulator_settings = QuimbSimulator(
        partial(
            quimb.tensor.CircuitMPS,
            max_bond=100,
            cutoff=1e-8,
        ),
        autodiff_backend="jax",
    )

    aqc_target_mps = tensornetwork_from_circuit(target_circuit, simulator_settings)
    
    good_mps = tensornetwork_from_circuit(good_circuit, simulator_settings)

    print("Target MPS maximum bond dimension:",aqc_target_mps.psi.max_bond())
    print("Good MPS maximum bond dimension:",good_mps.psi.max_bond())
     
    
    starting_fidelity = abs(compute_overlap(good_mps, aqc_target_mps)) ** 2
    print(f"Starting fidelity: {starting_fidelity:.6f}")

    aqc_stopping_fidelity = 1
    aqc_max_iterations = 500

    stopping_point = 1.0 - aqc_stopping_fidelity
    objective = MaximizeStateFidelity(aqc_target_mps, aqc_ansatz, simulator_settings)

    def callback(intermediate_result: OptimizeResult):
        fidelity = 1 - intermediate_result.fun
        print(f"{datetime.datetime.now()} Intermediate result: Fidelity {fidelity:.8f}")
        if intermediate_result.fun < stopping_point:
            raise StopIteration

    print("Testing initial objective and gradient...")

    """
    objective_value, objective_gradient = objective.loss_function(
        aqc_initial_parameters
    )
    """

    #print("Initial objective:", objective_value)
    #print("Gradient shape:", objective_gradient.shape)

    result = minimize(objective,aqc_initial_parameters,method="L-BFGS-B",jac=True,options={"maxiter": aqc_max_iterations,"maxls":50,"ftol":1e-12,"gtol":1e-8},callback=callback)
    """
    if result.status not in (0, 1, 99):
        raise RuntimeError(
            f"Optimization failed: {result.message} (status={result.status})"
        )
    """ 

    iterations = result.nit
    print(f"Done after {iterations} iterations.")

    final_fidelity = float(1.0 - result.fun)
    print(f"Final AQC fidelity: {final_fidelity:.8f}")
    
    aqc_final_parameters = result.x
    final_circuit = aqc_ansatz.assign_parameters(aqc_final_parameters)
    final_circuit.compose(subsequent_circuit,inplace=True)

    aqc_circuits = []
    aqc_circuits.append(final_circuit)

    aqc_circuits_measured = []

    for circuit in aqc_circuits:
        qc = circuit.copy()
        qc.measure_all()
        aqc_circuits_measured.append(qc)

    pm = generate_preset_pass_manager(backend=device,optimization_level=3)

    isa_aqc_circuits = pm.run(aqc_circuits_measured)

    tag = "AQC"

    return isa_aqc_circuits,qc_state_prep,tag,final_fidelity,iterations

# This function compresses just U, without the initial state attached.
# Then it creates the Krylov circuits and transpiles them.
# It returns a list of the transpiled circuits that are ready to be executed on hardware.
# "Series" method
def AQC_SKQD_v2(hamiltonian,num_sites,evol_method: str,krylov_dim,target_trotter,shallow_trotter,dt,device,service):

    # I want the total evolution time to be equal to dt. So the baseline circuit should have evolution time dt. 
    # The AQC circuit has 3/4 of dt, and the subsequent circuit has 1/4 of dt
    time = dt / 4
    aqc_evolution_time = time * 3
    subsequent_evolution_time = time

    # Create the quantum register to compose the circuits to
    num_orbitals = num_sites*2
    hf = QuantumCircuit(num_orbitals)
    qc_state_prep = hf # The initial state is just all zeros

    if evol_method == "SuzukiTrotter":
        # Define two time evolution circuits, one that is extremely shallow (low trotter steps) and one that is extremely deep (high trotter steps)
        # First copy the initial state to the circuit
        target_circuit = qc_state_prep.copy()
        target_circuit.compose(
            generate_time_evolution_circuit(hamiltonian,synthesis=SuzukiTrotter(order=2,reps=target_trotter),time=(aqc_evolution_time))
            ,inplace=True) # Time should be same for both circuits
           
        good_circuit = qc_state_prep.copy() 
        good_circuit.compose(
            generate_time_evolution_circuit(hamiltonian,synthesis=SuzukiTrotter(order=2,reps=shallow_trotter),time=(aqc_evolution_time)),
            inplace=True)

        subsequent_num_trotter_steps = 1
        subsequent_circuit = generate_time_evolution_circuit(
                    hamiltonian,
                    synthesis=SuzukiTrotter(order=2,reps=subsequent_num_trotter_steps),
                    time=subsequent_evolution_time)

    else:
        print("Invalid string for evol_method argument")

    aqc_ansatz, aqc_initial_parameters = generate_ansatz_from_circuit(good_circuit)
    
    print("Number of sites:", num_sites)
    print("Krylov dimension:", krylov_dim)
    print("Target Trotter steps:", target_trotter)
    print("Shallow Trotter steps:", shallow_trotter)

    print(
        "Target 2Q depth:",
        target_circuit.depth(
            lambda x: x.operation.num_qubits == 2
        ),
    )

    print(
        "Good-circuit 2Q depth:",
        good_circuit.depth(
            lambda x: x.operation.num_qubits == 2
        ),
    )

    print(
        "Ansatz 2Q depth:",
        aqc_ansatz.depth(
            lambda x: x.operation.num_qubits == 2
        ),
    )

    print("Number of AQC parameters:", len(aqc_initial_parameters))

    simulator_settings = QuimbSimulator(
        partial(
            quimb.tensor.CircuitMPS,
            max_bond=256,
            cutoff=1e-10,
        ),
        autodiff_backend="jax",
    )

    aqc_target_mps = tensornetwork_from_circuit(target_circuit, simulator_settings)
    
    good_mps = tensornetwork_from_circuit(good_circuit, simulator_settings)

    print(
        "Target MPS maximum bond dimension:",
        aqc_target_mps.psi.max_bond(),
    )
    print(
        "Good MPS maximum bond dimension:",
        good_mps.psi.max_bond(),
    )
     
    
    starting_fidelity = abs(compute_overlap(good_mps, aqc_target_mps)) ** 2
    print(f"Starting fidelity: {starting_fidelity:.6f}")

    aqc_stopping_fidelity = 1
    aqc_max_iterations = 500

    stopping_point = 1.0 - aqc_stopping_fidelity
    objective = MaximizeStateFidelity(aqc_target_mps, aqc_ansatz, simulator_settings)

    def callback(intermediate_result: OptimizeResult):
        fidelity = 1 - intermediate_result.fun
        print(f"{datetime.datetime.now()} Intermediate result: Fidelity {fidelity:.8f}")
        if intermediate_result.fun < stopping_point:
            raise StopIteration

    print("Testing initial objective and gradient...")

    """
    # This chunk of code produces a LOOKUP NOTFOUND error. It is not necessary for the optimization, so I take it out
    objective_value, objective_gradient = objective.loss_function(
        aqc_initial_parameters
    )
    """

    #print("Initial objective:", objective_value)
    #print("Gradient shape:", objective_gradient.shape)

    result = minimize(objective,aqc_initial_parameters,method="L-BFGS-B",jac=True,options={"maxiter": aqc_max_iterations,"maxls":50,"ftol":1e-12,"gtol":1e-8},callback=callback)
    """
    if result.status not in (0, 1, 99):
        raise RuntimeError(
            f"Optimization failed: {result.message} (status={result.status})"
        )
    """ 

    iterations = result.nit
    print(f"Done after {iterations} iterations.")

    final_fidelity = float(1.0 - result.fun)
    print(f"Final AQC fidelity: {final_fidelity:.8f}")
    
    aqc_final_parameters = result.x
    final_circuit = aqc_ansatz.assign_parameters(aqc_final_parameters)
    final_circuit.compose(subsequent_circuit,inplace=True)

    tag = "AQC_v2"

    # Create the initial state
    num_orbitals = num_sites*2
    hf = QuantumCircuit(num_orbitals)
    flips = neel(num_orbitals)
    hf.x(flips)
    qc_state_prep = hf

    aqc_circuits = []
    for k in range(krylov_dim):
        circ = qc_state_prep.copy()
        for i in range(k):
            circ.compose(final_circuit,inplace=True)
        circ.measure_all()
        aqc_circuits.append(circ)

    pm = generate_preset_pass_manager(
        backend=device,
        optimization_level=3
    )

    isa_aqc_circuits = pm.run(aqc_circuits)

    return isa_aqc_circuits,qc_state_prep,tag,final_fidelity,iterations,final_circuit