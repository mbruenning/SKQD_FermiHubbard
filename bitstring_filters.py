from collections import Counter

"""
    This script contains functions for filtering out bitstrings that do not preserve physical quantities in our system.
"""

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

