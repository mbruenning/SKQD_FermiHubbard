from qiskit_nature.second_q.operators import FermionicOp
from qiskit.quantum_info import SparsePauliOp

"""
    Functions for generating fermionic Hamiltonians.
    Currently there is only two functions, each for the 1D chain lattice. One is interleaved ordering and the other is block ordering
    Block ordering is best for 1D chains
"""

# This function is for interleaved ordering. Qiskit Nature uses block ordering
def one_dim_ferm_ham_interleaved(num_sites,t,U):
    
    num_orbitals = num_sites*2
    
    data = {} # Dictionary that will be an argument in the FermionicOp module

    def add_term(label, coeff):
        data[label] = data.get(label, 0.0) + coeff

    # For the hopping terms
    i = 0
    while i < num_orbitals:
        j = i + 2

        if j < num_orbitals:
            add_term(f"+_{int(i)} -_{int(j)}", -t)
            add_term(f"+_{int(j)} -_{int(i)}", -t)

        i += 1
        
    # For the Coulomb terms
    i = 0
    while i < (num_orbitals-1):
        up = i
        down = i + 1

        add_term(f"+_{up} -_{up} +_{down} -_{down}", U)

        i += 2

    return FermionicOp(data, num_orbitals)

# This function uses block ordering which reduces the need for long Pauli Z strings
def one_dim_ferm_ham_block(num_sites,t,U):
    
    num_orbitals = num_sites*2
    
    data = {} # Dictionary that will be an argument in the FermionicOp module

    def add_term(label, coeff):
        data[label] = data.get(label, 0.0) + coeff

    # For the hopping terms
    i_up = 0
    while i_up < num_sites-1:
        i_down = i_up + num_sites
        j_down = i_down + 1
        j_up = i_up + 1

        # Spin up neighboring interactions
        add_term(f"+_{int(i_up)} -_{int(j_up)}", -t)
        add_term(f"+_{int(j_up)} -_{int(i_up)}", -t)

        # For spin down neighboring interactions
        if j_up < num_orbitals and j_down < num_orbitals:
            add_term(f"+_{int(i_down)} -_{int(j_down)}", -t)
            add_term(f"+_{int(j_down)} -_{int(i_down)}", -t)

        i_up += 1
        
    # For the Coulomb terms
    i = 0
    while i < (num_sites):
        up = i
        down = i + num_sites

        add_term(f"+_{up} -_{up} +_{down} -_{down}", U)

        i += 1

    return FermionicOp(data, num_orbitals)