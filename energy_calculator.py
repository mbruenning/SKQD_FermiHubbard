from qiskit_addon_sqd.counts import counts_to_arrays
from qiskit_addon_sqd.qubit import solve_qubit, project_operator_to_subspace
from scipy.linalg import eigh
import numpy as np

# Define arguments for eigsh that is called in the solve_qubit module
scipy_kwargs = {"k": 1, "which": "SA"}

# This function returns the ground state energies and the dimension of the reduced Hamiltonian for each Krylov dimension as lists
def gse_for_krylovdims(counts_cumulative,num_orbitals,hamiltonian):
    ground_state_energies = [] # Empty list to append ground state energy from each Krylov dimension into
    ham_dims = [] # Empty list to append the reduced Hamiltonian dimension from each Krylov dimension into. Important for computing classical resources needed
    for idx, counts in enumerate(counts_cumulative):
        
        num_bitstrings = len(counts) # Number of bitstrings directly corresponds to reduced Hamiltonian dimension
        print(num_bitstrings)
        ham_dims.append(num_bitstrings) # Append to the list
        
        bitstring_matrix, probs = counts_to_arrays(counts=counts) # Organize the bitstrings into a matrix. This is matrix S in the eigenvalue problem
        
        #print(f"For dim {idx+1}, the dimension of the reduced Hamiltonian to be diagonalized is {num_bitstrings}")
        
        # Everything in this if statement is a workaround if there are only 1 or 2 unique bit strings that were selected. Amarnath wrote this chunk
        # Typically, this only useful for the 1st Krylov dimension, which never returns a good ground state energy anyways
        if len(bitstring_matrix) == 1 or len(bitstring_matrix) == 2:
            # Only 1 or 2 bitstrings so dense solver is needed
            ground_state_energies.append(0)
            print("Only 1 or 2 bitstrings for this Krylov dimension. Dense solver is needed. Using 0 as energy...")
            """
            # Compute indices for bitstrings
            indices = [sum(b * (1 << i) for i, b in enumerate(bs)) for bs in bitstring_matrix]
            
            # Project Hamiltonian
            H_dense = hamiltonian.to_matrix()
            H_sub = H_dense[np.ix_(indices, indices)]
            
            # Use dense solver for small matrices
            eigenvals, eigenstates = eigh(H_sub)
            eigenvals = eigenvals[:1]  # Take smallest eigenvalue (matches k=1)
            eigenstates = eigenstates[:, :1]
            
            gs_en = np.min(eigenvals)
            ground_state_energies.append(gs_en)
            """
            continue

        # Project the Hamiltonian onto the subspace and solve for the eigenvalues. This function calls eigsh  
        eigenvals, eigenstates = solve_qubit(bitstring_matrix, hamiltonian, verbose=False, **scipy_kwargs) 
        
        gs_en = np.min(eigenvals) # Compute the ground state for a given Krylov dimension
        ground_state_energies.append(gs_en) # Append to the list
        
    return ground_state_energies,ham_dims