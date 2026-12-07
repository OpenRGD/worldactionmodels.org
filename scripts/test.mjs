import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
const cwd=fileURLToPath(new URL('../',import.meta.url));
if(Number(process.versions.node.split('.')[0])<22)throw new Error('Node.js 22+ required');
const build=spawnSync(process.execPath,['build.mjs'],{cwd,stdio:'inherit'});
if(build.error || build.status!==0)process.exit(build.status || 1);
const candidates=process.platform==='win32'?[['py','-3'],['python'],['python3']]:[['python3'],['python']];
for(const [cmd,...args] of candidates){
 const probe=spawnSync(cmd,[...args,'-c','import sys; sys.exit(0 if sys.version_info >= (3,9) else 1)'],{cwd,stdio:'ignore'});
 if(probe.error || probe.status!==0)continue;
 const check=spawnSync(cmd,[...args,'-X','utf8','scripts/validate.py'],{cwd,stdio:'inherit'});
 if(check.error || check.status!==0)process.exit(check.status || 1);
 const audit=spawnSync(cmd,[...args,'-X','utf8','scripts/test_candidate_audit.py'],{cwd,stdio:'inherit'});
 if(audit.error || audit.status!==0)process.exit(audit.status || 1);
 const identity=spawnSync(cmd,[...args,'-X','utf8','scripts/test_identity_lab.py'],{cwd,stdio:'inherit'});
 process.exit(identity.error?1:(identity.status??1));
}
throw new Error('Python 3.9+ required');
