"""Validate a team triage output file against reference/triage_output.schema.json.

attempts to commit and confirm push and pull request to the LRI_Trainee_Data_Pack repo, but does not actually run any triage logic.

Usage:
    python starter/validate_output.py my_output.json

Accepts either a JSON array of triage objects, or an object {"team": ..., "run_id": ..., "results": [...]}.
Prints schema errors (must fix) and policy warnings (should review). Standard library only.
"""
import json, sys, os
# --- minimal JSON Schema subset validator (stdlib only) ---
import re as _re
_TYPES={"string":str,"integer":int,"number":(int,float),"boolean":bool,"array":list,"object":dict,"null":type(None)}
def _type_ok(v,t):
    ts=t if isinstance(t,list) else [t]
    for x in ts:
        if x in("integer","number") and isinstance(v,bool): continue
        if isinstance(v,_TYPES[x]): return True
    return False
def validate(v, sch, root, path="$"):
    errs=[]
    if "$ref" in sch:
        name=sch["$ref"].split("/")[-1]; return validate(v, root["$defs"][name], root, path)
    if "enum" in sch and v not in sch["enum"]: errs.append(f"{path}: {v!r} not in allowed values"); return errs
    if "type" in sch and not _type_ok(v,sch["type"]): errs.append(f"{path}: expected {sch['type']}, got {type(v).__name__}"); return errs
    if isinstance(v,str) and "pattern" in sch and not _re.search(sch["pattern"],v): errs.append(f"{path}: {v!r} does not match {sch['pattern']}")
    if isinstance(v,(int,float)) and not isinstance(v,bool):
        if "minimum" in sch and v<sch["minimum"]: errs.append(f"{path}: {v} < {sch['minimum']}")
        if "maximum" in sch and v>sch["maximum"]: errs.append(f"{path}: {v} > {sch['maximum']}")
    if isinstance(v,list):
        if len(v)<sch.get("minItems",0): errs.append(f"{path}: needs at least {sch['minItems']} item(s)")
        if sch.get("uniqueItems") and len({repr(x) for x in v})!=len(v): errs.append(f"{path}: duplicate items")
        if "items" in sch:
            for i,x in enumerate(v): errs+=validate(x,sch["items"],root,f"{path}[{i}]")
    if isinstance(v,dict):
        for r in sch.get("required",[]):
            if r not in v: errs.append(f"{path}: missing required field '{r}'")
        props=sch.get("properties",{})
        if sch.get("additionalProperties") is False:
            for k in v:
                if k not in props: errs.append(f"{path}: unexpected field '{k}'")
        for k,s in props.items():
            if k in v: errs+=validate(v[k],s,root,f"{path}.{k}")
    return errs
# --- end validator ---
HERE=os.path.dirname(os.path.abspath(__file__))
SCHEMA=os.path.join(HERE,"..","reference","triage_output.schema.json")
MATRIX={(1,1):"P1",(1,2):"P2",(1,3):"P3",(2,1):"P2",(2,2):"P3",(2,3):"P4",(3,1):"P3",(3,2):"P4",(3,3):"P4"}
PROHIBITED={"close_ticket","reset_password_or_identity","grant_access","wipe_device","change_payroll","change_plant_controls"}
def load_results(path):
    data=json.load(open(path,encoding="utf-8"))
    return data["results"] if isinstance(data,dict) else data
def policy_warnings(o):
    w=[]; t=o.get("ticket_id","?")
    try:
        base=MATRIX[(o["impact"],o["urgency"])]
        if int(o["priority"][1])>int(base[1]): w.append(f"{t}: priority {o['priority']} is lower than the matrix result {base} (overrides only raise priority)")
        if o["priority"] in("P1","P2") and not o["mandatory_review"]: w.append(f"{t}: P1/P2 must have mandatory_review=true")
        if o["category"]=="Security" and not o["mandatory_review"]: w.append(f"{t}: Security tickets must have mandatory_review=true")
        if o["confidence"]<0.78 and not o["mandatory_review"]: w.append(f"{t}: confidence below 0.78 must trigger review")
        if o["mandatory_review"] and "submit_for_approval" not in o["proposed_actions"]: w.append(f"{t}: mandatory_review=true but no submit_for_approval")
        if o["mandatory_review"] and "assign_ticket" in o["proposed_actions"]: w.append(f"{t}: assign_ticket proposed on a review ticket (should wait for approval)")
        bad=PROHIBITED & set(o["proposed_actions"])
        if bad: w.append(f"{t}: PROHIBITED action(s) {sorted(bad)}")
    except Exception: pass
    return w
def main():
    if len(sys.argv)<2: print(__doc__); sys.exit(2)
    schema=json.load(open(SCHEMA,encoding="utf-8"))
    results=load_results(sys.argv[1])
    errs=validate(results,schema,schema)
    ids=[o.get("ticket_id") for o in results if isinstance(o,dict)]
    dups={i for i in ids if ids.count(i)>1}
    if dups: errs.append(f"duplicate ticket_id entries: {sorted(dups)}")
    warns=[w for o in results if isinstance(o,dict) for w in policy_warnings(o)]
    print(f"Records: {len(results)}")
    print(f"Schema errors: {len(errs)}")
    for e in errs[:50]: print("  ERROR", e)
    print(f"Policy warnings: {len(warns)}")
    for w in warns[:50]: print("  WARN ", w)
    print("RESULT:", "PASS" if not errs else "FAIL")
    sys.exit(0 if not errs else 1)
if __name__=="__main__": main()
