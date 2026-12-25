from register import *
def inventory():
 rows=[]
 logs=[read(p) for p in O.glob('*.json')]
 def item(k,name,role,evidence,access,terms='unknown',reuse='unknown',sample='',found='',groups='',rights=None):
  d=read(S/(k+'.json'))
  group=[l for l in logs if sample and l['id'].startswith(sample)]
  rows.append(dict(source=name,role=role,url=src(k),snapshot='sources/'+k if d.get('sha256') else 'sources/'+k+'.json',snapshot_sha256=d.get('sha256',sha(S/(k+'.json'))),retrieved_utc=d.get('utc','2026-12-25 time unknown'),http=d.get('status','timeout'),evidence=evidence,access=access,units_found=found,device_or_scene_frame=groups,individual_files_attempted=len(group),files_retained=sum('sha256' in g for g in group),research_use=terms,redistribution=reuse,terms_or_related_url=src(rights or k)))
 item('dp','DPReview D200','pair lead','RAW converters compared explicitly states simultaneous RAW+JPEG. Review available via web text. Studio RAW comparison uses software conversions.','local 403, no original pair located','unclear','permission required')
 item('pentax','PentaxForums 645Z Sample Photos','pair leads','Labeled RAW and original JPG/JPEG links separate from processed JPGs, no exposure declaration','first five listed in reviewsamples path, metadata/visual intake only','not established','withhold','px','21 link combinations','one review, physical device count unknown')
 item('studio-tests','PentaxForums studio','additional pair lead','RAW+ and in-camera JPEG explicitly stated for studio sequence only','full-size links below inaccessible')
 for k in ['studio645z','studiok3','studiod810']:
  item(k,k,'studio files','linked from Full-Size Downloads','HTTP 465 access denied',rights='studio-tests')
 for key,name,rights in [('fl','FloreView','fr'),('vl','VISION','vr')]:
  links=select(key)
  devices=len({u.split('/')[5] for u in links})
  assert len(links)==len(set(links))
  item(key,name,'JPEG intake','CSP Lab University of Florence. '+('Nat/jpeg-h264 natural scene photos, omit Flat and Extra-Data' if key=='fl' else 'images/nat native. Exclude natWA, natFBH, natFBL and flat.'),'individual files, rate limited','yes CC BY-SA 4.0','attribution, share alike on adaptations, indicate changes',key,str(len(links))+' unique JPEG URLs',str(devices)+' device folders'+(', 36 L/S combinations' if key=='fl' else ''),rights)
 item('fodb','FODB','JPEG lead','only orig. subset of interest','connection timed out, web unavailable',rights='paper')
 item('paper','Hadwiger and Riess, arXiv 2011.02241','documentation only','Abstract and p3 distinguish native from five social-media copies','same FODB source, no second dataset','dataset terms unknown','dataset terms unknown',groups='27 cameras, 143 scenes')
 item('rawlist','raw.pixls.us','decoder','Repository entries 758, 2262 and 3618, CC0 status and digest individually checked','individual originals','CC0','CC0','pix','3 selected','3 models, contributors unknown')
 item('raise','RAISE','decoder lead','Download page, minimum normal sample 1000. Flat-field archive around 5 GB.','large sets skipped','noncommercial research or education, cite','unknown')
 item('s24','SamsungLabs S24','discovery','Pro-mode ISP vs Lightroom described, separate denoised branch','Sync.com split links, JS page with no direct single file identified, no camera lineage adjudication')
 item('deepisp','DeepISP S7','discovery','project points to Kaggle tarball','requires login per publisher, skipped')
 item('columbia','Columbia PIM PRCG','discovery','download page','HTTP 403')
 save('source_inventory.csv',rows)
if __name__=='__main__':inventory()
