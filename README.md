# SKQD_FermiHubbard

## Overview

This repository contains Python scripts used to implement and analyze the Sample-Based Krylov Quantum Diagonalization (SKQD) for the Fermi-Hubbard model on IBM Quantum hardware and simulators.

The code includes:
- Hamiltonian generation
- Initial state generation
- Quantum circuit construction
- Hardware execution
- Bitstring post-processing
- Data analysis and plotting

Each .py script contains functions that are called inside the notebooks.

The energy values in exact_ground_state_energies.csv were calculated using Lanczos diagonalization WITHOUT periodic boundary conditions.

## Description of each script
### bitstring_filters.py
This script is responsible for post processing the bitstrings that are sampled from the quantum circuits.
These functions filter out bitstrings that do not preserve the physical quantities we know to be true, such as total number of electrons and total spin
### circuits.py
This script contains functions for generating circuits that are already transpiled for hardware. More functions can be added that reduce the circuit depth and two qubit gate count
### energy_calculator.py
This script contains a function that projects the Hamiltonian onto the space that is spanned by the filtered bitstrings and then computes the energy eigenvalues. The classical resource bottleneck occurs here. If there are a large amount of bistrings in the subspace, HPC will be needed.
### ferm_ham_generator.py
This script is responsible for generating the Hamiltonian in terms of Fermionic creation and annihilation operators. As we implement different geometries, we can add functions for generating the Hamiltonians of those geometries.
### initialstate_gen.py
This script generates the initial state that is to be time evolved in the SKQD process. The Neel state is often used in literature. It is necessary that the initial state has an overlap with the ground state to achieve convergence and more sophisticated methods could be implemented to ensure that.
### processing_bitstrings.py
This script returns all of the sampled bitstrings in a cumulative manner. So all of the sampled bitstrings are accrued in the [krylov_dimension-1] index

### process_hardware_results.ipynb
This notebook takes job ids stored in the .csv file from "hardware_runs.ipynb" and processes all the sampled bitstrings from each job

### simulator_runs_and_processing.ipynb
This notebook does the exact same as "hardware_runs.ipynb" and "process_hardware_results.ipynb" but all at once
