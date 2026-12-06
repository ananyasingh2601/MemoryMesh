"""Build the local source handoff from an explicit allowlist; no publication."""
import hashlib
import json
import re
from pathlib import Path
import zipfile

ROOT=Path(__file__).resolve().parents[1]


def main():
    private=ROOT.parent/'MemoryMesh_Submission_Private'/'participant.json'
    identity=json.loads(private.read_text(encoding='utf-8')) if private.exists() else {}
    private_values=[identity[k] for k in ('full_name','registration_id') if identity.get(k)]
    roots=['app','tests','scripts','eval','results']
    selected=[]
    for folder in roots:
        selected.extend(p for p in (ROOT/folder).rglob('*') if p.is_file()
                        and '__pycache__' not in p.parts and p.suffix in {'.py','.js','.css','.html','.svg','.json','.jsonl','.md'})
    names=['README.md','DESIGN.md','EVALUATION.md','SOURCE_NOTICE.md','.gitignore','.env.example',
           'requirements.txt','requirements.lock.txt','pytest.ini',
           'docs/architecture.md','docs/disclosures.md','docs/dependencies.json','docs/challenge-alignment.md',
           'docs/notice-corrections-smoke.md','docs/design-original.md',
           'submission/presentation.md','submission/form-draft.md','submission/demo-script.md',
           'submission/judge-questions.md','submission/READINESS.md',
           'output/playwright/reference-workbench-1366.png','output/playwright/submission-evidence.png',
           'output/playwright/reference-review.md','output/playwright/demo-verification.json']
    selected.extend(ROOT/name for name in names)
    selected=sorted(set(selected))
    out=ROOT/'submission/prepared'
    out.mkdir(parents=True,exist_ok=True)
    manifest={}
    with zipfile.ZipFile(out/'MemoryMesh-Source.zip','w',zipfile.ZIP_DEFLATED) as archive:
        for p in selected:
            relative=p.relative_to(ROOT).as_posix()
            data=p.read_bytes()
            # Participant identity values belong only in the separate private handoff.
            if p.suffix in {'.py','.js','.css','.html','.json','.jsonl','.md','.txt'}:
                text=data.decode('utf-8-sig')
                if re.search(r'\bSNH-[A-Z0-9]{8}\b',text) or any(value in text for value in private_values):
                    raise ValueError('Private participant information in selected file: '+relative)
            manifest[relative]=hashlib.sha256(data).hexdigest()
            archive.writestr('MemoryMesh/'+relative,data)
    (out/'Source-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    print(f'Source archive: {len(manifest)} files; private participant fields excluded.')


if __name__=='__main__':
    main()
