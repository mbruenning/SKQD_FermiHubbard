from qiskit_ibm_runtime import QiskitRuntimeService
import json

def get_QIC_service():
    with open("apikey.json", "r") as f:
        data = json.load(f)
    
    QIC_token = data["apikey"]
    
    service = QiskitRuntimeService(
        channel="ibm_cloud",
        token=QIC_token,
        instance="crn:v1:bluemix:public:quantum-computing:us-east:a/3fd1683bdb2f4bd7b5a9c16264e9531f:79fb3847-fb24-4992-9b85-7c386b888187::"
    )
    check = 2
    return service,check

def get_free_service():
    with open("free_apikey.json", "r") as f:
        data = json.load(f)
    
    free_token = data["apikey"]
    
    service = QiskitRuntimeService(
        channel="ibm_cloud",
        token=free_token,
        instance="crn:v1:bluemix:public:quantum-computing:us-east:a/bc7e2a256f7e4edeb29814cc6ef029fb:8df29af2-cae5-4733-b451-af3dd60e02a3::"
    )
    check = 1
    return service,check
    