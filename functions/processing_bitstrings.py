from collections import Counter
from .bitstring_filters import *
import json
from pathlib import Path

"""
    This function will take the results from a job and grab the counts of all the bitstrings, then perform the filtering.
    It returns the filtered bitstrings in a cumulative format and also prints all the required checks along the way
"""
def bitstring_processing(job,krylov_dim,shots,num_orbitals,savefile=False):
    counts_all = [job.result()[k].data.meas.get_counts() for k in range(krylov_dim)]

    if savefile:
        filepath = Path(savefile)
        filepath.parent.mkdir(parents=True, exist_ok=True)

        with open(filepath, "w") as f:
            json.dump(counts_all, f, indent=4)
    
    # Check: Ensure counts are populated and sum to shots (within tolerance for hardware noise)
    for i, counts in enumerate(counts_all):
        total_counts = sum(counts.values())
        if total_counts == 0:
            raise ValueError(f"No counts for circuit {i+1}: Sampler failed.")
        if abs(total_counts - shots) > shots * 0.05:  # Allow 5% tolerance for incomplete jobs.
            print(f"Warning: Circuit {i+1} has {total_counts} counts (expected ~{shots}).")
        print(f"Circuit {i+1} unique bitstrings: {len(counts)}, total samples: {total_counts}")
    print("Sampler check passed: Counts collected for all circuits.")

    # First filter the bitstrings that were sampled in each Krylov dimension
    filtered_bitstrings = []
    for idx, counts in enumerate(counts_all):
        filtered = bitstring_filter(counts,num_orbitals) # Call the filtering function
        if not filtered:
            print(f"No valid bitstrings for dim {idx+1}: Increase shots or check reference state.")
            continue
        filtered_bitstrings.append(filtered)
        total_filtered = sum(filtered.values())
        print(f"BEFORE ACCUMULATION: Dim {idx+1}: Filtered bitstrings: {len(filtered)}, samples: {total_filtered} ({total_filtered/sum(counts.values())*100:.1f}% of total)")

    # Now accumulate the counts for the filtered bitstrings
    counts_cumulative = []
    for i in range(krylov_dim):
        counter = Counter()
        for d in filtered_bitstrings[: i + 1]:
            counter.update(d)
        counts = dict(counter)
        counts_cumulative.append(counts)
        total_counts = sum(counts.values())
        print(f"POST ACCUMULATION: Dim {i+1}: Filtered bitstrings: {len(counts)}, samples: {total_counts}")

    return counts_cumulative

def bitstring_processing_COUNTS(counts_all,krylov_dim,shots,num_orbitals,savefile=False):

    if savefile:
        filepath = Path(savefile)
        filepath.parent.mkdir(parents=True, exist_ok=True)

        with open(filepath, "w") as f:
            json.dump(counts_all, f, indent=4)
    
    # Check: Ensure counts are populated and sum to shots (within tolerance for hardware noise)
    for i, counts in enumerate(counts_all):
        total_counts = sum(counts.values())
        if total_counts == 0:
            raise ValueError(f"No counts for circuit {i+1}: Sampler failed.")
        if abs(total_counts - shots) > shots * 0.05:  # Allow 5% tolerance for incomplete jobs.
            print(f"Warning: Circuit {i+1} has {total_counts} counts (expected ~{shots}).")
        print(f"Circuit {i+1} unique bitstrings: {len(counts)}, total samples: {total_counts}")
    print("Sampler check passed: Counts collected for all circuits.")

    # First filter the bitstrings that were sampled in each Krylov dimension
    filtered_bitstrings = []
    for idx, counts in enumerate(counts_all):
        filtered = bitstring_filter(counts,num_orbitals) # Call the filtering function
        if not filtered:
            print(f"No valid bitstrings for dim {idx+1}: Increase shots or check reference state.")
            continue
        filtered_bitstrings.append(filtered)
        total_filtered = sum(filtered.values())
        print(f"BEFORE ACCUMULATION: Dim {idx+1}: Filtered bitstrings: {len(filtered)}, samples: {total_filtered} ({total_filtered/sum(counts.values())*100:.1f}% of total)")

    # Now accumulate the counts for the filtered bitstrings
    counts_cumulative = []
    for i in range(krylov_dim):
        counter = Counter()
        for d in filtered_bitstrings[: i + 1]:
            counter.update(d)
        counts = dict(counter)
        counts_cumulative.append(counts)
        total_counts = sum(counts.values())
        print(f"POST ACCUMULATION: Dim {i+1}: Filtered bitstrings: {len(counts)}, samples: {total_counts}")

    return counts_cumulative

"""
    This function uses the self consistent configuration recovery technique to recover bad bitstrings
    It grabs the counts and accumulates them before performing the bitstring recovery method
    Returns the bitstring matrices 
"""
def recover_bitstrings(job,krylov_dim,shots,num_orbitals,iterations,num_batches):
    matrices = []
    counts_all = [job.result()[k].data.meas.get_counts() for k in range(krylov_dim)]
    # Now accumulate the counts for the filtered bitstrings
    counts_cumulative = []
    for i in range(krylov_dim):
        counter = Counter()
        for d in counts_all[: i + 1]:
            counter.update(d)
        counts = dict(counter)
        counts_cumulative.append(counts)
        total_counts = sum(counts.values())
        print(f"POST ACCUMULATION: Dim {i+1}: Filtered bitstrings: {len(counts)}, samples: {total_counts}")

    for idx,counts in enumerate(counts_cumulative):
        print(f"Processing bitstrings in Krylov Dimension {idx}")

        bitstring_matrix_full,probs_arr_full = counts_to_arrays(counts)
        
        
        
