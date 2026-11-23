# SKQD_FermiHubbard

## Overview

This repository contains the code used to implement and analyze the Sample-Based Krylov Quantum Diagonalization (SKQD) algorithm for the Fermi-Hubbard model on IBM Quantum hardware and simulators.

The code includes:
- Hamiltonian generation
- Initial state generation
- Quantum circuit construction
- Hardware execution
- Bitstring post-processing
- Diagonalizing the Hamiltonian in a subspace

The energy values in exact_ground_state_energies.csv were calculated using Lanczos diagonalization WITHOUT periodic boundary conditions.

## How to make your own calculations?
The SKQD_run.py file contains all the important settings that need to be specified to perform an SKQD calculation. Simply edit the SKQD_run.py file and then run it. First, you will need to add your own IBM Quantum Platform credentials into the service_grabber_EXAMPLE.py file. It has a function for a free account and for a premium account. Once you add your own credentials, rename the file to service_grabber.py.

## Description of each script
### bitstring_filters.py
This script is responsible for post processing the bitstrings that are sampled from the quantum circuits.
These functions filter out bitstrings that do not preserve the physical quantities we know to be true, such as total number of electrons and total spin
### circuits.py
This script contains functions for generating circuits that are already transpiled for hardware
### energy_calculator.py
This script contains a function that projects the Hamiltonian onto the space that is spanned by the filtered bitstrings and then computes the energy eigenvalues. If there are a large amount of bistrings in the subspace, HPC will be needed.
### ferm_ham_generator.py
This script is responsible for generating the Hamiltonian in terms of Fermionic creation and annihilation operators. As we implement different geometries, we can add functions for generating the Hamiltonians of those geometries.
### initialstate_gen.py
This script generates the initial state that is to be time evolved in the SKQD process. The Neel state is often used in literature. It is necessary that the initial state has an overlap with the ground state to achieve convergence and more sophisticated methods could be implemented to ensure that.
### processing_bitstrings.py
This script returns all of the sampled bitstrings in a cumulative manner. So all of the sampled bitstrings are accrued in the [krylov_dimension-1] index
### execute_jobs.py
This script includes functions that can use Qiskit Functions to execute the runs. Your IBM account needs access to these in order to use them.
