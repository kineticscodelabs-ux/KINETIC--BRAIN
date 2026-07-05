import sys
from app import App

def main():
    app = App()
    print("=======================================")
    print("      KINETIC-BRAIN OS (CLI)           ")
    print("=======================================")
    
    if len(sys.argv) > 1:
        intent = " ".join(sys.argv[1:])
    else:
        intent = input("Enter your command: ")
        
    print(f"\n[USER] {intent}\n")
    
    report = app.start_workflow(intent)
    
    print("\n=======================================")
    print("          EXECUTION REPORT             ")
    print("=======================================")
    if report["status"] == "success":
        for step in report["report"]:
            print(f"[{step['result']}] {step['action']} -> {step['target']}")
    else:
        print(f"FAILED: {report.get('error')}")

if __name__ == "__main__":
    main()
