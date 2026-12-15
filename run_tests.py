import csv, json, subprocess, shutil, hashlib, io
from profile_source import profile
SRC="input/practice-data.working.csv"
HDR="event_id,order_id,updated_at,region,amount,status\n"
def lines(): return open(SRC,newline="").read().splitlines()
def write(name, text):
    p=f"tests/{name}.csv"; open(p,"w",newline="").write(text); return p
L=lines()
cases=[]
# T01 normal
r=profile(SRC)
exp="160 records; event_id & order_id 160 unique/0 dup; updated_at 2026-01-01T08:00:00Z..2026-01-07T23:00:00Z; 0 null; sorted"
obs=f"{r['record_count']} records; event_id {r['event_id']['unique']} unique/{r['event_id']['duplicate_values']} dup; order_id {r['order_id']['unique']} unique/{r['order_id']['duplicate_values']} dup; ts {r['updated_at']['min']}..{r['updated_at']['max']}; {r['updated_at']['null_count']} null; sorted={r['updated_at']['sorted_ascending']}"
ok=(r['record_count']==160 and r['event_id']['unique']==160 and r['order_id']['unique']==160 and r['updated_at']['min']=="2026-01-01T08:00:00Z" and r['updated_at']['max']=="2026-01-07T23:00:00Z" and r['updated_at']['null_count']==0 and r['updated_at']['sorted_ascending'])
cases.append(("T01","Normal input (practice-data.csv)",exp,obs,ok,"logs/T01_normal.log; output/profile-report.json"))
# T02 header only + zero-byte
p=write("T02a_header_only",HDR); r=profile(p)
ok=r['record_count']==0 and r['event_id']['unique']==0 and r['updated_at']['min'] is None
cases.append(("T02a","Missing input: header-only file","No crash; record_count=0; min/max timestamp null; 0 unique keys",f"record_count={r['record_count']}; event_id unique={r['event_id']['unique']}; ts min={r['updated_at']['min']}",ok,"tests/T02a_header_only.csv"))
p=write("T02b_zero_byte",""); r=profile(p)
ok=r['record_count']==0 and r['field_count']==0
cases.append(("T02b","Missing input: zero-byte file","No crash; record_count=0; field_count=0; schema_matches_dictionary=False",f"record_count={r['record_count']}; field_count={r['field_count']}; schema_matches={r['schema_matches_dictionary']}",ok and r['schema_matches_dictionary'] is False,"tests/T02b_zero_byte.csv"))
# T03 duplicate keys
p=write("T03_duplicate_keys","\n".join(L+[L[1]])+"\n"); r=profile(p)
ok=r['record_count']==161 and r['event_id']['duplicate_values']==1 and r['event_id']['excess_duplicate_rows']==1 and r['order_id']['duplicate_values']==1
cases.append(("T03","Constraint violation: duplicate key (row 1 appended again)","161 records; event_id & order_id each 1 duplicated value (EVENT-0001/ORDER-0001)",f"{r['record_count']} records; event_id dup={r['event_id']['duplicate_examples']}; order_id dup={r['order_id']['duplicate_examples']}",ok,"tests/T03_duplicate_keys.csv"))
# T04 bad/null timestamps
M=L[:]; M[3]="EVENT-0002,ORDER-0002,,South,489,pending".replace("EVENT-0002","EVENT-0002") ; M=L[:]
M[2]="EVENT-0001,ORDER-0001,,North,426,open"                       # null (line 3 uses index 2 -> line 3)
M[5]="EVENT-0004,ORDER-0004,01/01/2026 11:00,West,565,pending"       # bad format
p=write("T04_bad_timestamps","\n".join(M)+"\n"); r=profile(p)
u=r['updated_at']
ok=u['null_count']==1 and u['unparseable_count']==1
cases.append(("T04","Constraint violation: null + wrong-format timestamp","1 null and 1 unparseable timestamp reported; not silently filled",f"null_count={u['null_count']}; unparseable={u['unparseable_examples']}",ok,"tests/T04_bad_timestamps.csv"))
# T05 out of order
M=L[:]; M[10],M[11]=M[11],M[10]
p=write("T05_out_of_order","\n".join(M)+"\n"); r=profile(p); u=r['updated_at']
ok=(not u['sorted_ascending']) and len(u['out_of_order_lines'])==1
cases.append(("T05","Constraint violation: two rows swapped (ordering)","sorted_ascending=False; 1 out-of-order line flagged",f"sorted_ascending={u['sorted_ascending']}; out_of_order_lines={u['out_of_order_lines']}",ok,"tests/T05_out_of_order.csv"))
# T06 input integrity
a=hashlib.sha256(open("input/practice-data.original.csv","rb").read()).hexdigest()
b=hashlib.sha256(open("input/practice-data.working.csv","rb").read()).hexdigest()
cases.append(("T06","Original input unmodified after all runs","Original input unchanged: original SHA-256 == working-copy SHA-256",f"{a[:16]}.. == {b[:16]}..",a==b,"input/SHA256SUMS.txt"))
# T07 cross-check vs supplied profile-report.json
sup=json.load(open("reference/supplied-profile-report.json")); r=profile(SRC)
keys=[("record_count",r['record_count']),("field_count",r['field_count']),("event_id_unique",r['event_id']['unique']),("order_id_unique",r['order_id']['unique']),
("updated_at_min",r['updated_at']['min']),("updated_at_max",r['updated_at']['max']),("updated_at_null_count",r['updated_at']['null_count']),
("region_counts",r['region_counts']),("status_counts",r['status_counts']),("amount_min",int(r['amount']['min'])),("amount_max",int(r['amount']['max']))]
mism=[k for k,v in keys if sup[k]!=v]
cases.append(("T07","Cross-check vs supplied profile-report.json","All compared metrics equal","mismatches: "+(", ".join(mism) or "none"),not mism,"reference/supplied-profile-report.json"))
with open("output/validation-results.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["test_id","test_case","expected","observed","pass_fail","evidence"])
    for c in cases: w.writerow([c[0],c[1],c[2],c[3],"Pass" if c[4] else "FAIL",c[5]])
for c in cases: print(c[0],"PASS" if c[4] else "FAIL","|",c[3])
