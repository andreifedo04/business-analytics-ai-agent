import csv, subprocess, sys, tempfile, pathlib, os
root=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
from check_submission import load_matches,digest,check_supervised,expect_failure,CheckFailure
from validate_revision import equivalent
with tempfile.TemporaryDirectory(prefix='synthetic-pipeline-') as td:
 p=pathlib.Path(td); raw=p/'data/raw/premier_league_2025_26.csv';raw.parent.mkdir(parents=True)
 clubs=[f'Synthetic club {i:02d}' for i in range(20)]
 fields=['Div','Date','HomeTeam','AwayTeam','FTHG','FTAG','FTR','HST','AST']+[f'Unused{i:03d}' for i in range(123)]
 with raw.open('w',newline='') as f:
  w=csv.writer(f);w.writerow(fields)
  for i,(h,a) in enumerate((h,a) for h in clubs for a in clubs if h!=a):
   hg=(i*17+2)%6;ag=(i*13)%5
   w.writerow(['E0','01/10/2025',h,a,hg,ag,'H' if hg>ag else 'A' if hg<ag else 'D',hg+1+i%3,ag+2+(i*3)%4]+['']*123)
 env=dict(os.environ,MPLCONFIGDIR=str(p/'.mplconfig'))
 print('SYNTHETIC PIPELINE TEST ONLY: invented clubs and scores; no project raw dataset accessed')
 before=digest(raw); rows=load_matches(raw,before)
 cp=subprocess.run([sys.executable,str(root/'src/analysis_home_advantage.py')],cwd=p,env=env,capture_output=True,text=True)
 print('Supervised script exit:',cp.returncode)
 if cp.returncode:
  print(cp.stderr);raise SystemExit(1)
 check_supervised(p,rows)
 print('Raw synthetic checksum unchanged:',digest(raw)==before)
 print('All four synthetic charts generated:',len(list((p/'results').glob('chart*.png')))==4)
 # Mutate temporary output to prove the checker rejects a bad live file.
 q=p/'results/test_results.csv';s=q.read_text();r=list(csv.DictReader(s.splitlines()));r[1]['statistic_two_sided']=str(float(r[1]['statistic_two_sided'])+1)
 with q.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(r[0]));w.writeheader();w.writerows(r)
 expect_failure(lambda:check_supervised(p,rows),'corrupted Wilcoxon two-sided statistic')
 assert equivalent({'a':[1.,2.]},{'a':[1.+1e-13,2.]})
 assert not equivalent({'a':[1.,2.]},{'a':[1.,3.]})
 print('[PASS] synthetic supervised integration and comparator tests')
