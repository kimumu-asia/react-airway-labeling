"""Run one prompt format on fault copies of airway cases (a local model through Ollama).
  react   tools, thought + action every step             act     tools, action only
  cot     text digest -> reasoning, then one answer      cot_sc  the cot prompt sampled N times at temperature 0.7, majority vote
  python run.py --cond react --faults <folder with plan.csv and copies/> --out runs/dev --url http://127.0.0.1:11434/api/chat

System prompt = prompts/common.md + prompts/block_<format>.md; nothing else differs between conditions
(the no-tool formats get a text digest of the case in the user turn).

Published copy for reference. It is the runner used in the experiment with three changes: imports of unpublished modules are
written out here, one in-house tool name is removed, and the choice of the target branch for control copies is left out.
It needs the case-file reader that tools/env.py imports, which is not part of this repository, so it does not run on its own.
No credentials are used: the model is a local Ollama server whose address is given with --url."""
import argparse, collections, csv, json, os, shutil, sys, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, f"{HERE}/tools")
from env import Env

MODEL, SEED, NUM_PREDICT, NUM_CTX, MAX_STEPS, MAX_INVALID = "gemma4:31b", 20261016, 900, 16384, 20, 3
SC_TEMPERATURE, SC_SAMPLES = 0.7, 21                            # as in the ReAct paper: temperature 0.7, 21 samples
CONDS = ["react", "act", "cot", "cot_sc"]
BLOCK = {"react": "react", "act": "act", "cot": "cot", "cot_sc": "cot"}
TOOL_CONDS = ("act", "react")
EXCLUDE = ["F014", "F021", "F024"]                              # development copies the three few-shot examples were written from (--dev)
USER = "Target branch: {t}. A quality check flagged this branch. Investigate and finish."
RETRY = "INVALID. Answer with one JSON object in the format given above."
DIGEST_NOTE = ("Tree links are listed as start>end name length_mm Dh_mm links_below (T = terminal). Listed: every named link and every "
               "unnamed link that starts at a node of a named link or one link below such a link.")


def system_prompt(cond):
    return open(f"{HERE}/prompts/common.md").read() + "\n" + open(f"{HERE}/prompts/block_{BLOCK[cond]}.md").read()


def chat(url, messages, temperature=0, seed=SEED):
    body = {"model": MODEL, "stream": False, "think": False, "format": "json", "messages": messages,
            "options": {"temperature": temperature, "seed": seed, "num_predict": NUM_PREDICT, "num_ctx": NUM_CTX}}
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r: o = json.load(r)
    return o["message"]["content"], int(o.get("prompt_eval_count", 0)), int(o.get("eval_count", 0))


def make_work(faults, fid, work):
    """Working copy of one fault copy: text files copied, images linked."""
    src = f"{faults}/copies/{fid}"; shutil.rmtree(work, ignore_errors=True); os.makedirs(work)
    for f in os.listdir(src):
        if f.endswith(".nii.gz"): os.symlink(os.path.realpath(f"{src}/{f}"), f"{work}/{f}")
        else: shutil.copy(f"{src}/{f}", work)


def target_of(p):
    """The flagged branch. A control copy (no fault) has no branch in the plan: the experiment drew one branch that has a value,
    with the copy's seed. That selection uses unpublished code, so here the plan must name the target."""
    if not p["branch"]: raise NotImplementedError("control copy: put the target branch in the plan")
    return p["branch"]


def digest(E):
    """Text digest of the copy for the no-tool prompts. Built from the read tools only (rename_table, value, children):
    no image evidence, and the same rule for every target (the digest does not point at the expected origin)."""
    F = E.F; named = [l for l in F.link if l[6] != "-"]; nodes = {int(x) for l in named for x in l[:2]}
    d1 = [l for l in F.link if l[6] == "-" and int(l[0]) in nodes]; ends = {int(l[1]) for l in d1}
    d2 = [l for l in F.link if l[6] == "-" and int(l[0]) in ends]; keep = {l[2] for l in named + d1 + d2}
    rows = []
    for l in F.link:
        if l[2] not in keep: continue
        k = E._link(l); rows.append(f"{k['start_node']}>{k['end_node']} {k['name']} {k['length_mm']} {k['Dh_mm']} {k['links_below']}" + (" T" if k["terminal"] else ""))
    return ("Rename table: " + " ".join(E.rename_table()["rows"]) + "\nTarget value: " + json.dumps(E.value(E.target)) +
            "\n" + DIGEST_NOTE + "\n" + "\n".join(rows))


def apply_answer(E, ans):
    """Adapter for the no-tool prompts: turn a one-shot answer {"cause", "action", "rename"} into the same tool calls an agent would make,
    so that all four conditions are scored on the same result format. Only the target row can be written."""
    log = []; rn = ans.get("rename")
    if isinstance(rn, dict) and rn.get("start_node") is not None and rn.get("end_node") is not None:
        args = {"branch": E.target, "start_node": rn["start_node"], "end_node": rn["end_node"]}
        log.append({"tool": "set_rename", "args": args, "result": E.call("set_rename", args)})
    args = {"cause": ans.get("cause"), "action": ans.get("action")}
    log.append({"tool": "finish", "args": args, "result": E.call("finish", args)})
    return log


def key(o):
    """What is voted on in cot_sc: cause, action and the rename nodes (the reasoning text is not part of the vote)."""
    rn = o.get("rename") if isinstance(o.get("rename"), dict) else {}
    return json.dumps([o.get("cause"), o.get("action"), rn.get("start_node"), rn.get("end_node")])


def one(p, a, sysm):
    fid = p["fault_id"]; out = f"{a.out}/{a.cond}/{fid}"; work = f"{out}/work"
    if os.path.exists(f"{out}/result.json"): return None
    make_work(a.faults, fid, work); target = target_of(p); E = Env(work, target); t0 = time.time(); log = []; tok = [0, 0]; pmax = 0; invalid = 0; stop = "max_steps"; extra = {}
    user = USER.format(t=target) + ("" if a.cond in TOOL_CONDS else "\n" + digest(E))
    msgs = [{"role": "system", "content": sysm}, {"role": "user", "content": user}]
    if a.cond in TOOL_CONDS:                                     # thought/action -> observation loop
        for step in range(MAX_STEPS):
            try: raw, pi, po = chat(a.url, msgs); tok[0] += pi; tok[1] += po; pmax = max(pmax, pi)
            except Exception as x: stop = f"model_error:{type(x).__name__}"; break
            try: o = json.loads(raw); tool, args = o["tool"], o.get("args") or {}; assert isinstance(tool, str) and isinstance(args, dict)
            except Exception:
                invalid += 1; log.append({"step": step, "raw": raw[:500], "invalid": True}); msgs += [{"role": "assistant", "content": raw}, {"role": "user", "content": RETRY}]
                if invalid >= MAX_INVALID: stop = "invalid_output"; break
                continue
            res = E.call(tool, args); txt = json.dumps(res, ensure_ascii=False)[:3500]
            log.append({"step": step, "tool": tool, "args": args, "thought": o.get("thought"), "extra_keys": sorted(set(o) - {"tool", "args", "thought"}), "result": txt})
            msgs += [{"role": "assistant", "content": raw}, {"role": "user", "content": "RESULT: " + txt}]
            if E.finished: stop = "finish"; break
    else:                                                        # one answer (cot) or a vote over samples (cot_sc); the adapter makes the edit and the finish call
        answers = []; n = a.samples if a.cond == "cot_sc" else 1
        for i in range(n):
            m = list(msgs); o = None
            for _ in range(MAX_INVALID if n == 1 else 1):        # cot: up to 3 tries as in the tool loop; cot_sc: an invalid sample is dropped
                try: raw, pi, po = (chat(a.url, m, SC_TEMPERATURE, SEED + i) if a.cond == "cot_sc" else chat(a.url, m)); tok[0] += pi; tok[1] += po; pmax = max(pmax, pi)
                except Exception as x: stop = f"model_error:{type(x).__name__}"; break
                try: o = json.loads(raw); assert isinstance(o, dict) and "cause" in o; break
                except Exception: o = None; invalid += 1; log.append({"sample": i, "raw": raw[:500], "invalid": True}); m += [{"role": "assistant", "content": raw}, {"role": "user", "content": RETRY}]
            if o is not None: answers.append(o); log.append({"sample": i, "answer": o, "reasoning": o.get("reasoning")})
        if answers:
            votes = collections.Counter(key(o) for o in answers); top = max(votes.values())
            win = next(o for o in answers if votes[key(o)] == top)                    # majority; a tie goes to the earliest sample among the tied answers
            extra = {"samples": n, "valid_samples": len(answers), "votes": dict(votes), "winner_votes": top}
            log += [{"adapter": True, **l, "result": json.dumps(l["result"])} for l in apply_answer(E, win)]
            stop = "finish" if E.finished else "bad_answer"
        elif not stop.startswith("model_error"): stop = "invalid_output"
    res = {"fault_id": fid, "cond": a.cond, "case": p["case"], "target": target, "finish": E.finished, "stop": stop, "steps": len(log), "invalid": invalid,
           "tools": [l.get("tool") for l in log if l.get("tool")], "edits": E.edits, "tokens_in": tok[0], "tokens_out": tok[1], "seconds": round(time.time() - t0, 1),
           "model": MODEL, "prompt_max": pmax, "ctx_overflow": pmax + NUM_PREDICT > NUM_CTX} | extra
    json.dump(log, open(f"{out}/transcript.json", "w"), indent=1, ensure_ascii=False); json.dump(res, open(f"{out}/result.json", "w"), indent=1)
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--cond", required=True, choices=CONDS); ap.add_argument("--faults", required=True)
    ap.add_argument("--out", required=True); ap.add_argument("--url", required=True); ap.add_argument("--ids"); ap.add_argument("--samples", type=int, default=SC_SAMPLES)
    ap.add_argument("--dev", action="store_true", help="the fault folder is the development set: skip the example copies")
    a = ap.parse_args(); sysm = system_prompt(a.cond); ids = set(a.ids.split(",")) if a.ids else None
    for p in csv.DictReader(open(f"{a.faults}/plan.csv")):
        if (ids and p["fault_id"] not in ids) or (a.dev and p["fault_id"] in EXCLUDE): continue
        r = one(p, a, sysm)
        if r: print(r["fault_id"], r["target"], r["stop"], r["finish"], "steps", r["steps"], "tok", r["tokens_in"] + r["tokens_out"], f"{r['seconds']}s", flush=True)
