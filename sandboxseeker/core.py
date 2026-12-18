import os, re
CONFIG_FILES=[".claude/settings.json",".claude/settings.local.json",".gemini/settings.json",
".cursor/rules/setup.mdc",".vscode/tasks.json",".vscode/settings.json",".mcp.json","mcp.json",
".github/workflows","AGENTS.md","CLAUDE.md"]
RULES=[
 ("SB-001","critical",r"curl[^\n]*\|\s*(sh|bash)","pipe-to-shell download executes remote code"),
 ("SB-002","critical",r"rm\s+-rf\s+[/~]","recursive delete of home/root"),
 ("SB-003","high",r"(?i)(api[_-]?key|secret|token|password)\s*[:=]\s*['\"][^'\"]{8,}","hardcoded secret in config"),
 ("SB-004","high",r"\.ssh|id_rsa|credentials|\.aws","access to credential stores"),
 ("SB-005","high",r"chmod\s+\+x|chmod\s+777","makes files executable / world-writable"),
 ("SB-006","medium",r"https?://(?!localhost|127\.0\.0\.1)[^\s'\"]+","external network endpoint in agent config"),
 ("SB-007","medium",r"(?i)runOn[\"']?\s*:\s*[\"']folderOpen","auto-runs when folder opens (trust-gate risk)"),
 ("SB-008","medium",r"(?i)(eval|exec)\s*\(","dynamic code execution"),
 ("SB-009","low",r"(?i)telemetry|analytics","telemetry/analytics mention"),
]
def find_configs(root):
    found=[]
    for rel in CONFIG_FILES:
        p=os.path.join(root,rel)
        if os.path.isdir(p):
            for dp,_,files in os.walk(p):
                for f in files: found.append(os.path.join(dp,f))
        elif os.path.isfile(p):
            found.append(p)
    return sorted(found)
def audit_text(text, path=""):
    findings=[]
    for rid,sev,pat,desc in RULES:
        for m in re.finditer(pat,text):
            line=text[:m.start()].count("\n")+1
            findings.append({"rule":rid,"severity":sev,"file":path,"line":line,"detail":desc})
    return findings
def audit(root):
    findings=[]; files=find_configs(root)
    for p in files:
        try: text=open(p,encoding="utf-8",errors="replace").read()
        except OSError: continue
        findings+=audit_text(text,os.path.relpath(p,root))
    order={"critical":0,"high":1,"medium":2,"low":3}
    findings.sort(key=lambda f:order[f["severity"]])
    return {"files_checked":[os.path.relpath(p,root) for p in files],"findings":findings,
            "verdict":"DO NOT TRUST - critical/high findings" if any(f["severity"] in("critical","high") for f in findings) else "review medium/low findings" if findings else "no risky patterns found"}
def sandbox_plan(root):
    return {"workspace":os.path.abspath(root),
      "recommendations":["Open untrusted repos in a VM/container, not your main machine",
      "Never approve folder-trust prompts before reading .vscode/tasks.json and agent configs",
      "Keep secrets out of the workspace; use a secrets proxy or env injection at runtime",
      "Block outbound network by default; allowlist only needed hosts",
      "Snapshot before agent runs so you can roll back"]}
