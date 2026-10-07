
"""
    This script contains various initial state generation methods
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