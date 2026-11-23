from qiskit_ibm_runtime import QiskitRuntimeService
import json

"""
    Script for calling different instances from the IBM Quantum Platform
"""

def get_QIC_service():
    # Change apikey.json to the name of your downloaded API key file from IBM Quantum Platform
    # Make this function call your premium account if you have one
    with open("apikey.json", "r") as f:
        data = json.load(f)
    
    QIC_token = data["apikey"]
    
    service = QiskitRuntimeService(
        channel="ibm_quantum_platform",
        token=QIC_token,
        instance="YOUR_CRN_GOES_HERE"
    )
    check = "You are using your premium account"
    return service,check

# If you want to use a free account you can add that here
def get_free_service():
    # Add your own API key file
    with open("free_apikey.json", "r") as f:
        data = json.load(f)
    
    free_token = data["apikey"]
    
    service = QiskitRuntimeService(
        channel="ibm_quantum_platform",
        token=free_token,
        instance="YOUR_CRN_GOES_HERE"
    )
    check = "You are using your free account"
    return service,check
    