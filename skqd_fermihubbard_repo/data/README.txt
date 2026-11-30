====================================================================================================================
Data archive for "Benchmarking Sample-based Krylov Quantum Diagonalization Methods for Hubbard Models on Near Term Superconducting Quantum Computers"
by Matthew Bruenning, Amarnath Chakraborty, and Pontus Laurell
====================================================================================================================

The data set contains the following files:

Filename						Description
-----------------------------------------------------------------------------------------------------------------------------
results.csv						SKQD calculation results on ibm-boston, ibm-kingston, and ibm-phoenix
simulator_results.csv					SKQD calculations using the Aer Simulator
AQC_v2_results.csv					SKQD-AQC calculations using ibm-boston, ibm-kingston, and ibm-phoenix
skqd_{job_id}.txt					Metadata for L = 6 SKQD calculations shown in the appendix
counts_{job_id}.txt					Bitstring counts returned from the jobs. Metadata for these counts are in skqd_{job_id}.txt
circuit_metrics_{backend}_{mapping_method}.csv 		Quantum circuit metrics for a given backend and mapping method