from qiskit_addon_sqd.counts import counts_to_arrays
from qiskit_addon_sqd.qubit import solve_qubit, project_operator_to_subspace
from scipy.linalg import eigh
import numpy as np

# This function takes the cumulative counts and returns the filtered counts. It is designed for conserving S_z=0 and the number of electrons for half-filled
def bitstring_filter(counts,num_orbitals):
    num_sites = num_orbitals // 2
    filtered_counts = {}
    for bitstring,count in counts.items():
        if len(bitstring) != num_orbitals: # Make sure the length is equal to the number of orbitals
            continue
        # print("Length of bitstring is equal to the number of orbitals") # Use this to check whether or not the condition is passed
        bits = [int(b) for b in reversed(bitstring)]
        total_electrons = num_sites # FOR HALF-FILLED
        num_electrons = sum(bits)
        if total_electrons != num_electrons:
            continue
        # print("Electron number is conserved") # Use this to check whether or not the condition is passed
        num_up = 0 # Number of spin up electrons
        num_down = 0 # Number of spin down electrons
        i = 0
        while i < num_sites:
            j = i + (num_sites)
            num_up += bits[i] # Spin ups are the first half of the indices
            num_down += bits[j] # Spin downs are the second half of the indices
            i += 1
        if num_up != num_down: # For S_z = 0
            continue
        # print("Spin is conserved") # Use this to check whether or not the condition is passed
        filtered_counts[''.join(reversed([str(b) for b in bits]))] = count
    return filtered_counts

scipy_kwargs = {"k": 1, "which": "SA"}

def gse_for_krylovdims(counts_cumulative,num_orbitals,hamiltonian):
    ground_state_energies = [] # Empty list to append ground state energy from each Krylov dimension into
    ham_dims = [] # Empty list to append the reduced Hamiltonian dimension from each Krylov dimension into. Important for computing classical resources needed
    for idx, counts in enumerate(counts_cumulative):
        
        counts = bitstring_filter(counts,num_orbitals) # Apply the filters
        
        num_bitstrings = len(counts) # Number of bitstrings directly corresponds to reduced Hamiltonian dimension
        ham_dims.append(num_bitstrings) # Append to the list
        
        bitstring_matrix, probs = counts_to_arrays(counts=counts) # Organize the bitstrings into a matrix. This is matrix S in the eigenvalue problem
        
        #print(f"For dim {idx+1}, the dimension of the reduced Hamiltonian to be diagonalized is {num_bitstrings}")
        
        # Everything in this if statement is a workaround if there are only 1 or 2 unique bit strings that were selected. Amarnath wrote this chunk
        # Typically, this only useful for the 1st Krylov dimension, which never returns a good ground state energy anyways
        if len(bitstring_matrix) == 1 or len(bitstring_matrix) == 2:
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
            continue

        # Project the Hamiltonian onto the subspace and solve for the eigenvalues. This function calls eigsh  
        eigenvals, eigenstates = solve_qubit(bitstring_matrix, hamiltonian, verbose=False, **scipy_kwargs) 
        
        gs_en = np.min(eigenvals) # Compute the ground state for a given Krylov dimension
        ground_state_energies.append(gs_en) # Append to the list
        
    return ground_state_energies,ham_dims