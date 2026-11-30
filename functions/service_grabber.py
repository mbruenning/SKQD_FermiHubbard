from qiskit_ibm_runtime import QiskitRuntimeService
import json

"""
    Script for calling different instances from the IBM Quantum Platform
"""

def get_QIC_service():
    with open("apikey.json", "r") as f:
        data = json.load(f)
    
    QIC_token = data["apikey"]
    
    service = QiskitRuntimeService(
        channel="ibm_quantum_platform",
        token=QIC_token,
        instance="crn:v1:bluemix:public:quantum-computing:us-east:a/3fd1683bdb2f4bd7b5a9c16264e9531f:79fb3847-fb24-4992-9b85-7c386b888187::"
    )
    check = "You are using your premium account"
    return service,check

def get_free_service():
    with open("free_apikey.json", "r") as f:
        data = json.load(f)
    
    free_token = data["apikey"]
    
    service = QiskitRuntimeService(
        channel="ibm_quantum_platform",
        token=free_token,
        instance="crn:v1:bluemix:public:quantum-computing:us-east:a/bc7e2a256f7e4edeb29814cc6ef029fb:8df29af2-cae5-4733-b451-af3dd60e02a3::"
    )
    check = "You are using your free account"
    return service,check

def get_integrator_service():
    with open("apikey.json", "r") as f:
        data = json.load(f)
    
    token = data["apikey"]
    
    service = QiskitRuntimeService(
        channel="ibm_quantum_platform",
        token=token,
        instance="crn:v1:bluemix:public:quantum-computing:us-east:a/3fd1683bdb2f4bd7b5a9c16264e9531f:46794ccc-dbf9-49e3-b0aa-7e8826f611d9::"
    )
    check = "You are using the workflow integrator"
    return service,check
    