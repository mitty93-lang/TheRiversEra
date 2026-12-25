"""SolarSeason Ledger: retrospective aggregate monthly electricity arithmetic."""
import argparse,calendar,csv,hashlib,io,json,math,os,sys,tempfile,zipfile
from fractions import Fraction as F
from decimal import Decimal,localcontext
from pathlib import Path
ROOT=Path(__file__).resolve().parent
CREDIT='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC'
UP='0f62cbcb164ad10da2584ff753b73681352f47cd53deecec7f32492fa909396f'
DATA='e98b15128e364ed56dca10169301c8cfc67c23b58dbccf253d9f68f08079789c'
SOURCES='e2d4dc1d94082a7ddb72df054004fc49c428c43060fa279557a1502bb82726ce'
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode()
def read(path,limit):
 p=Path(path)
 if p.is_symlink()or not p.is_file():raise ValueError("regular local file required")
 with p.open('rb')as f:b=f.read(limit+1)
 if len(b)>limit:raise ValueError("input too large")
 return b
def native():
 u=ROOT/'upstream';m=read(u/'SHA256SUMS',4096)
 if u.is_symlink()or sha(m)!=UP:raise ValueError("native manifest mismatch")
 for row in m.decode().splitlines():
  h,n=row.split('  ',1)
  if Path(n).name!=n or sha(read(u/n,100000))!=h:raise ValueError("native member mismatch")
 sys.path.insert(0,str(u));from arithmetic import balance
 return balance
def exact(v):
 # All reported energy quantities use terminating decimal fractions.
 with localcontext() as c:
  c.prec=50
  s=format(Decimal(v.numerator)/Decimal(v.denominator),'f')
 if F(s)!=v:raise ArithmeticError("nonterminating energy value")
 return s.rstrip('0').rstrip('.')if '.'in s else s
def load():
 d=read(ROOT/'data/eia-2024-pv.csv',4096);src=read(ROOT/'data/sources.json',16384)
 if sha(d)!=DATA or sha(src)!=SOURCES:raise ValueError("fixed primary data/provenance mismatch")
 rows=list(csv.DictReader(io.StringIO(d.decode('ascii'),newline='')))
 if len(rows)!=12:raise ValueError("expected complete historical year")
 for i,r in enumerate(rows,1):
  if set(r)!={'year','month','time_adjusted_capacity_mw','capacity_factor_pct'}or r['year']!='2024'or r['month']!=calendar.month_name[i]or not F(0)<F(r['capacity_factor_pct'])<=100 or F(r['time_adjusted_capacity_mw'])<=0:raise ValueError("unexpected historical data")
 return rows,json.loads(src)
def accounting(g,eta,balance):
 # Fixed paper labels, not actual energy dispatch, operation, or sizing.
 direct=F(40);path=F(30);unassigned=g-direct-path
 if unassigned<0 or not F(0)<=eta<=1:raise ValueError("fixed example outside its arithmetic domain")
 returned=path*eta;loss=path-returned;residual=g-(direct+returned+loss+unassigned)
 native_res=balance(float(g),0.0,0.0,float(unassigned),float(direct),float(returned),float(loss))
 if residual or abs(native_res)>1e-10:raise ArithmeticError("energy conservation mismatch")
 return {'direct_label_kwh':direct,'conversion_input_label_kwh':path,'returned_label_kwh':returned,'conversion_loss_kwh':loss,'unassigned_label_kwh':unassigned,'exact_residual_kwh':residual}
def analyze():
 rows,sources=load();balance=native();out=[];total_g=F(0)
 rates=[(70,'hypothetical assumption'),(82,'2019 EIA utility-fleet measured reference'),(90,'hypothetical assumption')]
 totals={n:{k:F(0)for k in ('direct_label_kwh','conversion_input_label_kwh','returned_label_kwh','conversion_loss_kwh','unassigned_label_kwh','exact_residual_kwh')}for n,_ in rates}
 for i,r in enumerate(rows,1):
  h=calendar.monthrange(2024,i)[1]*24
  factor=F(r['capacity_factor_pct'])/100
  # One arbitrary kW of reference normalization, not a proposed installation.
  g=F(h)*factor;total_g+=g
  for n,label in rates:
   q=accounting(g,F(n,100),balance)
   for k,v in q.items():totals[n][k]+=v
   out.append({'month':r['month'],'hours':h,'published_utility_scale_pv_capacity_factor_pct':r['capacity_factor_pct'],'published_time_adjusted_utility_capacity_mw':r['time_adjusted_capacity_mw'],'normalized_reference_ac_kwh':exact(g),'rte_pct':n,'rte_basis':label,**{k:exact(v)for k,v in q.items()}})
 annual=[{'rte_pct':n,'rte_basis':label,'normalized_reference_ac_kwh':exact(total_g),**{k:exact(v)for k,v in totals[n].items()}}for n,label in rates]
 first=[x for x in out if x['rte_pct']==70]
 high=max(first,key=lambda x:F(x['normalized_reference_ac_kwh']));low=min(first,key=lambda x:F(x['normalized_reference_ac_kwh']))
 return {'schema':'solarseason-ledger.v1','credit':CREDIT,'historical_year':2024,'data_sha256':DATA,'source_metadata_sha256':SOURCES,'reference_normalization':'monthly hours × reported capacity factor × 1 arbitrary reference kW; no actual plant or home estimate','fixed_accounting_assumptions':{'direct_label_kwh_per_month':40,'conversion_input_label_kwh_per_month':30,'unassigned_label':'remaining hypothetical monthly reference energy','prior_stored_kwh':0,'end_stored_kwh':0,'rte_cases_pct':[70,82,90]},'context_only':{'2024_us_residential_retail_kwh_per_customer_month':865,'not_a_model_input':True},'historical_reference_hours':sum(x['hours']for x in first),'normalized_reference_year_kwh':exact(total_g),'normalized_hour_weighted_capacity_factor_exact':str(total_g/F(8784)),'highest_reference_month':high['month'],'highest_reference_month_kwh':high['normalized_reference_ac_kwh'],'lowest_reference_month':low['month'],'lowest_reference_month_kwh':low['normalized_reference_ac_kwh'],'rows':out,'annual':annual,'sources':sources}
def output():
 r=analyze();buf=io.StringIO(newline='');w=csv.DictWriter(buf,fieldnames=list(r['rows'][0]),lineterminator='\n');w.writeheader();w.writerows(r['rows'])
 lines=['SolarSeason Ledger — 2024 retrospective reference study',CREDIT,'','EIA utility-fleet PV monthly capacity factors; one arbitrary kW normalization, not actual residential generation. The 865 kWh/customer/month aggregate retail figure is context only.','Fixed hypothetical paper allocations: 40 kWh direct label, 30 kWh conversion-input label per month. No intraday allocation, device or operation.','',f"Reference year: {r['normalized_reference_year_kwh']} kWh for the one-kW arithmetic normalizer across {r['historical_reference_hours']} h.",f"Highest / lowest reference months: {r['highest_reference_month']} {r['highest_reference_month_kwh']} kWh / {r['lowest_reference_month']} {r['lowest_reference_month_kwh']} kWh.",'','Annual exact energy ledger (all quantities kWh for the one-kW arithmetic normalizer)']
 for a in r['annual']:lines.append(f"  {a['rte_pct']}% ({a['rte_basis']}): direct {a['direct_label_kwh']}; conversion input {a['conversion_input_label_kwh']}; returned {a['returned_label_kwh']}; loss {a['conversion_loss_kwh']}; unassigned {a['unassigned_label_kwh']}; exact residual {a['exact_residual_kwh']}.")
 lines+=['','Sources: U.S. Energy Information Administration Table 4.8.B (2026-10-21 release), 2019 fleet RTE reference (2021-02-12 article), 2024 residential retail context (2025-05-12 article). Exact citations in sources.json. Monthly aggregate totals cannot establish intraday supply or residential performance.']
 return {'report.json':enc(r),'monthly.csv':buf.getvalue().encode(),'report.txt':('\n'.join(lines)+'\n').encode(),'eia-2024-pv.csv':read(ROOT/'data/eia-2024-pv.csv',4096),'sources.json':read(ROOT/'data/sources.json',16384)}
def packet():
 files=output();files['SHA256SUMS']=''.join(f'{sha(b)}  {n}\n'for n,b in sorted(files.items())).encode();buf=io.BytesIO()
 with zipfile.ZipFile(buf,'w')as z:
  for n,b in sorted(files.items()):
   i=zipfile.ZipInfo(n,(2020,1,1,0,0,0));i.create_system=3;i.external_attr=0o100600<<16;z.writestr(i,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
 return buf.getvalue()
def write(p,b):
 p=Path(p)
 if p.exists()or p.is_symlink()or not p.parent.is_dir():raise ValueError("fresh output required")
 with tempfile.TemporaryDirectory(dir=p.parent)as d:
  q=Path(d)/'study';q.write_bytes(b);q.chmod(0o600);os.link(q,p)
def main():
 p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest='action',required=True);s.add_parser('review');s.add_parser('build').add_argument('output');s.add_parser('verify').add_argument('packet');a=p.parse_args()
 try:
  if a.action=='review':print(enc(analyze()).decode(),end='')
  else:
   b=packet()
   if a.action=='build':write(a.output,b)
   elif read(a.packet,2_000_000)!=b:raise ValueError("study packet differs from exact replay")
   print(enc({'bytes':len(b),'sha256':sha(b)}).decode(),end='')
  return 0
 except (ValueError,ArithmeticError,OSError,TypeError,KeyError,RecursionError)as e:p.exit(2,"Held: "+str(e)+'\n')
if __name__=='__main__':raise SystemExit(main())
