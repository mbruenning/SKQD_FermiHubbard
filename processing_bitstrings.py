from collections import Counter

"""
    This function will take the results from a job and grab the counts of all the bitstrings and then filter them.
    It returns the filtered bitstrings and also prints all the required checks along the way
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

def bitstring_processing(job,krylov_dim,shots,num_orbitals):
    counts_all = [job.result()[k].data.meas.get_counts() for k in range(krylov_dim)]

    # Check: Ensure counts are populated and sum to shots (within tolerance for hardware noise)
    for i, counts in enumerate(counts_all):
        total_counts = sum(counts.values())
        if total_counts == 0:
            raise ValueError(f"No counts for circuit {i+1}: Sampler failed.")
        if abs(total_counts - shots) > shots * 0.05:  # Allow 5% tolerance for incomplete jobs. Not entirely sure what incomplete jobs means
            print(f"Warning: Circuit {i+1} has {total_counts} counts (expected ~{shots}).")
        print(f"Circuit {i+1} unique bitstrings: {len(counts)}, total samples: {total_counts}")
    print("Sampler check passed: Counts collected for all circuits.")

    counts_cumulative = [] # Accumulates all the counts in the counts_cumulative[krylov_dim-1]. Should match the numbers on my histogram above
    for i in range(krylov_dim):
        counter = Counter()
        for d in counts_all[: i + 1]:
            counter.update(d)
        counts = dict(counter)
        counts_cumulative.append(counts)

    for idx, counts in enumerate(counts_cumulative):
        filtered = bitstring_filter(counts,num_orbitals)
        if not filtered:
            print(f"No valid bitstrings for dim {idx+1}: Increase shots or check reference state.")
            continue
        total_filtered = sum(filtered.values())
        print(f"Dim {idx+1}: Filtered bitstrings: {len(filtered)}, samples: {total_filtered} ({total_filtered/sum(counts.values())*100:.1f}% of total)")

    return counts_cumulative

