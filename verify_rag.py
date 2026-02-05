from core.memory_manager import MemoryManager
import shutil
import os
from core.config import Config

def verify_rag():
    print("Initializing Memory Manager...")
    # Ensure clean state for test if needed, but we want to test persistence
    # So we won't delete unless it's a fresh test run we want
    
    mem = MemoryManager()
    
    # Test Data
    fact = "My favorite color is blue."
    query = "What is my favorite color?"
    
    print(f"Adding memory: '{fact}'")
    mem.add_memory(fact, metadata={"type": "test"})
    
    print("Querying memory immediately...")
    results = mem.query_memory(query, n_results=1)
    print(f"Immediate Result: {results}")
    
    if results and fact in results[0]: # Chroma returns list of lists? No, my manager flattens it
        pass
    else:
        # My manager returns results['documents'][0] which is a list of strings
        if results and fact in results:
             print("Immediate retrieval successful.")
        else:
             print("Immediate retrieval FAILED.")

    # Simulate Persistence Check
    print("Re-initializing Memory Manager (simulating restart)...")
    del mem
    mem2 = MemoryManager()
    results2 = mem2.query_memory(query, n_results=1)
    print(f"Persistent Result: {results2}")
    
    if results2 and fact in results2:
        print("Persistence verified: SUCCESS")
    else:
        print("Persistence check: FAILED")

if __name__ == "__main__":
    verify_rag()
