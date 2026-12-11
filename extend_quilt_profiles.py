from pathlib import Path
P=Path(__file__).resolve().parent
f=P/'qa_121_batch.py'
s=f.read_text(encoding='utf-8-sig')
old="""   assert (qdon/'java-args.txt').exists(),'No verified Quilt launch profile'
   args=[json.loads(l) for l in (qdon/'java-args.txt').read_text(encoding='utf-8-sig').splitlines() if l.strip()]
   donor=qdon"""
new="""   if (qdon/'java-args.txt').exists():
    args=[json.loads(l) for l in (qdon/'java-args.txt').read_text(encoding='utf-8-sig').splitlines() if l.strip()]
    donor=qdon
   else:
    # Construct an isolated Quilt launch from exact Fabric client libraries and the
    # already tested Quilt 0.30.2 launcher; only the mapping archives change.
    template=qdon.parent/'qa-quilt-1.21.7'
    qa=[json.loads(l) for l in (template/'java-args.txt').read_text(encoding='utf-8-sig').splitlines() if l.strip()]
    qcp=[Path(x) for x in qa[qa.index('-cp')+1].split(';')]
    qinter=next(i for i,x in enumerate(qcp) if x.name=='intermediary-1.21.7.jar')
    finter=next(i for i,x in enumerate(fcp) if x.name==f'intermediary-{mc}.jar')
    fl=next(i for i,x in enumerate(fcp) if x.name.startswith('fabric-loader-'))
    hashed=next(x for x in qcp if x.name=='hashed-1.21.7.jar')
    target=hashed.parent.parent/mc/f'hashed-{mc}.jar'
    assert target.exists(),target
    loadercp=[target if x==hashed else fcp[finter] if i==qinter else x for i,x in enumerate(qcp[:qinter+1])]
    newcp=loadercp+fcp[fl+1:]
    assert all(x.exists() for x in newcp)
    assert any(hashlib.sha1(x.read_bytes()).hexdigest()==g['client_sha1'] for x in official if x in newcp)
    args[args.index('-cp')+1]=';'.join(map(str,newcp))
    idx=next(i for i,x in enumerate(args) if x.endswith('.KnotClient'))
    args[idx]='org.quiltmc.loader.impl.launch.knot.KnotClient'
    print('QA_QUILT_PROFILE',mc,'quilt-loader-0.30.2',flush=True)"""
assert old in s
s=s.replace(old,new)
f.write_text(s,encoding='utf-8')
print('QUILT_FALLBACK_READY')
