import argparse, json, sys
from .core import audit, sandbox_plan
def main(argv=None):
    p=argparse.ArgumentParser(prog="sandboxseeker",description="Audit AI-agent config files in a repo before you trust/open it. Finds auto-run tasks, pipe-to-shell, hardcoded secrets, credential access.")
    p.add_argument("path",nargs="?",default=".")
    p.add_argument("--json",action="store_true")
    p.add_argument("--plan",action="store_true",help="print a sandbox plan for this workspace")
    p.add_argument("--fail-on",choices=["critical","high","medium","low"])
    args=p.parse_args(argv)
    result=audit(args.path)
    if args.plan: result["plan"]=sandbox_plan(args.path)
    if args.json:
        print(json.dumps(result,indent=2))
    else:
        print(f"Checked {len(result['files_checked'])} agent config file(s)")
        for f in result["findings"]:
            print(f"[{f['severity'].upper()}] {f['rule']} {f['file']}:{f['line']} - {f['detail']}")
        print("Verdict:",result["verdict"])
        if args.plan:
            print("\nSandbox plan:")
            for r in result["plan"]["recommendations"]: print("-",r)
    if args.fail_on:
        order={"critical":0,"high":1,"medium":2,"low":3}
        if any(order[f["severity"]]<=order[args.fail_on] for f in result["findings"]):
            return 2
    return 0
if __name__=="__main__":
    sys.exit(main())
