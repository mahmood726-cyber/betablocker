"""Compare all 35 numerical fields directly with the pinned source PDF.

Usage: python analysis/verify_source.py --pdf /path/to/downloaded/source.pdf
Requires PyMuPDF. Source PDFs are not redistributed in this repository.
"""
import argparse,hashlib,json,re
from pathlib import Path
from reanalyse import ROOT,load_data

SOURCE_SHA='74c2f9403c61d35a58b09f2dae83668b6e2df8f0aa72de6d7482363ac27d2fb2'
SOURCE_URL='https://repisalud.isciii.es/rest/api/core/bitstreams/1af7641c-7ead-4015-8fb5-524b253065b8/content'
def verify(pdf):
    import fitz
    sha=hashlib.sha256(pdf.read_bytes()).hexdigest()
    if sha!=SOURCE_SHA: raise ValueError('Source fingerprint mismatch: inspect source version before changing the manifest')
    with fitz.open(pdf) as document: words=document[29].get_text('words',sort=True)
    canonical={r['trial']:r for r in load_data()}
    names=['REBOOT','REDUCE-AMI','BETAMI','DANBLOCK','CAPITAL-RCT']
    if set(canonical)!=set(names): raise ValueError('Unexpected canonical trial set')
    keys=['events_tx','n_tx','events_control','n_control','hr','ci_low','ci_high']
    rows=[]
    for name in names:
        anchors=[w for w in words if w[4].replace('−','-')==name]
        if len(anchors)!=1: raise ValueError('Source row not uniquely identified: '+name)
        line=' '.join(w[4] for w in sorted(words,key=lambda w:w[0]) if abs(w[1]-anchors[0][1])<4)
        values=re.findall(r'\d+(?:\.\d+)?',line)
        if len(values)!=8: raise ValueError('Unexpected source row layout: '+name)
        source={k:float(x) for k,x in zip(keys,values[:7])}
        for k,x in source.items():
            if x!=canonical[name][k]: raise ValueError('Extraction mismatch: '+name+' '+k)
        rows.append({'trial':name,'source_values':source,'all_7_fields_agree':True})
    return {'source_url':SOURCE_URL,'source_sha256':sha,'pdf_page':30,
            'canonical_sha256':hashlib.sha256((ROOT/'data/trials.csv').read_bytes()).hexdigest(),
            'numerical_fields_checked':35,'all_agree':True,'independent_human_verified':False,
            'method':'PDF word coordinates, row alignment, numeric token parsing; no inferential model functions used',
            'rows':rows}
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--pdf',type=Path,required=True)
    args=parser.parse_args();result=verify(args.pdf)
    (ROOT/'results/source_verification.json').write_text(json.dumps(result,indent=2)+'\n')
    print('Source verification PASS: all 35 numerical fields agree with the pinned PDF')
