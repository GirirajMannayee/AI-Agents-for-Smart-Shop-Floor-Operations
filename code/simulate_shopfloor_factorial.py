#!/usr/bin/env python3
"""
Reproducible synthetic discrete-event shop-floor factorial simulation.
All inputs are synthetic scenario assumptions. This is not a calibrated or
validated model of a physical manufacturing plant.

Run:
    python simulate_shopfloor_factorial.py

Dependencies:
    numpy, pandas, scipy, statsmodels (only for Holm adjustment)
"""
import os, itertools, heapq
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

N_STAGES=3; MACH_PER_STAGE=2; N_MACH=6; SEED=20261225
# Every plant parameter is read from one file, so that synthetic values can be replaced by measured ones.
PARAMETER_FILE=os.environ.get("PLANT_PARAMETERS",os.path.join(os.path.dirname(os.path.abspath(__file__)),"plant_parameters.csv"))
def load_parameters(path=PARAMETER_FILE):
    g=globals(); t=pd.read_csv(path)
    for k,v in zip(t.name,t.value): g[k]=float(v)
    g["N_REP"]=int(g["N_REP"]); g["N_JOBS"]=int(g["N_JOBS"]); g["N_FAMILIES"]=int(g["N_FAMILIES"]); g["buffer_cap"]=int(g["BUFFER_CAP"])
    for new,old in (("means","PROC_MEAN"),("sds","PROC_SD"),("power_proc","P_PROC")): g[new]=np.array([g[f"{old}_{i}"] for i in (1,2,3)])
load_parameters()
factors=["health_dispatch","preventive_maintenance","quality_inspection",
         "energy_management","material_coordination"]

def overlap(a,b,lo=0.0,hi=None):
    hi=SHIFT if hi is None else hi
    return max(0.0,min(b,hi)-max(a,lo))

def make_exogenous(rep):
    rng=np.random.default_rng(SEED+rep)
    proc=np.maximum(PROC_MIN,rng.normal(means[None,:],sds[None,:],size=(N_JOBS,N_STAGES)))
    deg=rng.uniform(WEAR_LOW,WEAR_HIGH,size=(N_JOBS,N_STAGES))
    failu=rng.random((N_JOBS,N_STAGES))
    repair=rng.uniform(REPAIR_LOW,REPAIR_HIGH,size=(N_JOBS,N_STAGES))
    defectu=rng.random((N_JOBS,N_STAGES))
    detectu=rng.random(N_JOBS)
    reworku=rng.random(N_JOBS)
    trans=np.stack([rng.uniform(ROUTE_A_LOW,ROUTE_A_HIGH,size=(N_JOBS,2)), rng.uniform(ROUTE_B_LOW,ROUTE_B_HIGH,size=(N_JOBS,2))],axis=-1)
    family=rng.integers(0,N_FAMILIES,size=N_JOBS)
    release=np.arange(N_JOBS)*RELEASE_INTERVAL+rng.uniform(0,RELEASE_JITTER,size=N_JOBS)
    due=release+DUE_ALLOWANCE
    return dict(proc=proc,deg=deg,failu=failu,repair=repair,defectu=defectu,
                detectu=detectu,reworku=reworku,trans=trans,family=family,release=release,due=due)

def simulate_v2(cfg,rep,exo):
    avail=np.zeros(N_MACH); health=np.ones(N_MACH); lastfam=np.full(N_MACH,-1)
    agv_avail=np.zeros(N_STAGES-1); machine_down=[[] for _ in range(N_MACH)]
    op_rows=[]; down_rows=[]; machine_rows=[]
    machine_proc=np.zeros(N_MACH); machine_setup=np.zeros(N_MACH); machine_wait=np.zeros(N_MACH)
    machine_maint=np.zeros(N_MACH); machine_repair=np.zeros(N_MACH); machine_quality=np.zeros(N_MACH)
    energy={k:0. for k in ["processing","setup","idle","maintenance","repair","inspection","rework","transport","startup"]}
    counts={"failures":0,"preventive_actions":0,"detected_defects":0,"reworked":0,"transport_wait":0.}
    job_defect=np.zeros(N_JOBS,dtype=int); job_escape=np.zeros(N_JOBS,dtype=int)
    job_final=np.zeros(N_JOBS); job_tardy=np.zeros(N_JOBS)
    incoming=exo["release"].copy()
    for s in range(N_STAGES):
        buffer_release=[]
        stage_completions=[]
        op_index_by_job={}
        for j0 in np.argsort(incoming,kind="stable"):
            j=int(j0); stage_arrival=float(incoming[j]); ready=stage_arrival; buffer_wait=0.
            if s>0:
                while buffer_release and buffer_release[0] <= ready:
                    heapq.heappop(buffer_release)
                if len(buffer_release)>=buffer_cap:
                    slot=heapq.heappop(buffer_release)
                    buffer_wait=max(0.,slot-ready); ready+=buffer_wait
            pool=list(range(s*2,s*2+2))
            m=min(pool,key=(lambda k: avail[k]+HEALTH_WEIGHT*(1-health[k])) if cfg["health_dispatch"] else (lambda k: avail[k]))
            pre_avail=float(avail[m]); base_start=max(ready,pre_avail)
            idle_gap=max(0.,base_start-pre_avail); machine_wait[m]+=idle_gap
            wake=0.
            if cfg["energy_management"] and idle_gap>=STANDBY_AFTER:
                active_idle=min(STANDBY_AFTER,idle_gap); standby=max(0.,idle_gap-active_idle)
                energy["idle"]+=active_idle*P_IDLE/60+standby*P_STANDBY/60
                wake=WAKE_UP; energy["startup"]+=E_RESTART
            else:
                energy["idle"]+=idle_gap*P_IDLE/60
            t=base_start+wake
            maintenance_dur=0.; maintenance_st=np.nan; maintenance_en=np.nan
            if cfg["preventive_maintenance"] and health[m]<PM_THRESHOLD:
                maintenance_dur=PM_DURATION; maintenance_st=t; maintenance_en=t+PM_DURATION
                down_rows.append((rep,cfg["config_id"],m+1,s+1,j+1,"preventive",maintenance_st,maintenance_en,PM_DURATION))
                machine_down[m].append((maintenance_st,maintenance_en,"preventive"))
                machine_maint[m]+=PM_DURATION; energy["maintenance"]+=PM_DURATION*P_SERVICE/60
                counts["preventive_actions"]+=1; t=maintenance_en
                health[m]=min(1.,health[m]+PM_GAIN)
            pf=min(FAIL_MAX,FAIL_BASE+FAIL_SLOPE*(1-health[m]))
            failed=bool(exo["failu"][j,s]<pf); repair_dur=0.; repair_st=np.nan; repair_en=np.nan
            if failed:
                repair_dur=float(exo["repair"][j,s]); repair_st=t; repair_en=t+repair_dur
                down_rows.append((rep,cfg["config_id"],m+1,s+1,j+1,"failure_repair",repair_st,repair_en,repair_dur))
                machine_down[m].append((repair_st,repair_en,"failure_repair"))
                machine_repair[m]+=repair_dur; energy["repair"]+=repair_dur*P_REPAIR/60
                counts["failures"]+=1; t=repair_en; health[m]=min(1.,health[m]+REPAIR_GAIN)
            if s>0:
                heapq.heappush(buffer_release,float(t))
            fam=int(exo["family"][j]); setup=SETUP_SAME if lastfam[m]==fam else SETUP_CHANGE
            setup_st=t; setup_en=t+setup
            energy["setup"]+=setup*P_SETUP/60; machine_setup[m]+=setup; t=setup_en
            proc=float(exo["proc"][j,s]); proc_st=t; proc_en=t+proc
            energy["processing"]+=proc*power_proc[s]/60; machine_proc[m]+=proc; t=proc_en
            pdef=min(DEFECT_MAX,DEFECT_BASE+DEFECT_SLOPE*(1-health[m]) + (DEFECT_CHANGE if lastfam[m]!=fam else 0))
            defect=bool(exo["defectu"][j,s]<pdef)
            job_defect[j]=int(job_defect[j] or defect)
            h_before=float(health[m]); health[m]=max(HEALTH_MIN,health[m]-float(exo["deg"][j,s])); lastfam[m]=fam
            inspection=0.; rework=0.; escaped=np.nan
            if s==N_STAGES-1:
                if cfg["quality_inspection"]:
                    inspection=INSPECT_MIN; t+=inspection; energy["inspection"]+=inspection*P_INSPECT/60
                    if job_defect[j] and exo["detectu"][j]<P_DETECT:
                        counts["detected_defects"]+=1; rework=REWORK_MIN; t+=rework
                        energy["rework"]+=rework*P_REWORK/60; counts["reworked"]+=1
                        # A reworked job escapes only if rework fails (probability 1 - REWORK_SUCCESS).
                        escaped=int(exo["reworku"][j]>=REWORK_SUCCESS)
                    else:
                        escaped=int(job_defect[j])
                else:
                    escaped=int(job_defect[j])
                job_escape[j]=escaped; job_final[j]=t
                job_tardy[j]=max(0.,t-float(exo["due"][j]))
                machine_quality[m]+=inspection+rework
            avail[m]=t
            row={
                "replication":rep,"seed":SEED+(rep-1),"config_id":cfg["config_id"],**cfg,
                "job_id":j+1,"stage":s+1,"machine_id":m+1,"family":fam,
                "release_time":float(exo["release"][j]),"stage_arrival_time":stage_arrival,
                "buffer_wait_min":buffer_wait,"machine_previous_available":pre_avail,
                "machine_idle_gap_min":idle_gap,"wake_up_min":wake,
                "maintenance_min":maintenance_dur,"maintenance_start":maintenance_st,"maintenance_end":maintenance_en,
                "failure":int(failed),"failure_probability":pf,"repair_min":repair_dur,"repair_start":repair_st,"repair_end":repair_en,
                "setup_min":setup,"setup_start":setup_st,"setup_end":setup_en,
                "processing_min":proc,"process_start":proc_st,"process_end":proc_en,
                "health_before":h_before,"health_after":health[m],"defect_probability":pdef,
                "defect_generated":int(defect),"job_defect_so_far":int(job_defect[j]),
                "inspection_min":inspection,"rework_min":rework,"escaped_defect":escaped,
                "transport_wait_min":0.,"transport_min":0.,"transport_start":np.nan,"transport_end":np.nan,"agv_id":0,"route_id":0,
                "operation_completion":t,
                "processing_energy_kwh":proc*power_proc[s]/60,"setup_energy_kwh":setup*P_SETUP/60
            }
            op_rows.append(row); op_index_by_job[j]=len(op_rows)-1
            stage_completions.append((t,j,m))
        if s<N_STAGES-1:
            # AGV requests are dispatched in operation-completion order.
            for seq,(completion,j,m) in enumerate(sorted(stage_completions,key=lambda x:x[0])):
                route_times=exo["trans"][j,s]
                route=int(np.argmin(route_times)) if cfg["material_coordination"] else 0
                trans_start=max(completion,agv_avail[s]); wait=trans_start-completion
                trans=float(route_times[route]); trans_end=trans_start+trans
                agv_avail[s]=trans_end; energy["transport"]+=trans*P_TRANSPORT/60
                counts["transport_wait"]+=wait
                idx=op_index_by_job[j]
                op_rows[idx]["transport_wait_min"]=wait; op_rows[idx]["transport_min"]=trans
                op_rows[idx]["transport_start"]=trans_start; op_rows[idx]["transport_end"]=trans_end
                op_rows[idx]["agv_id"]=1; op_rows[idx]["route_id"]=route+1
                incoming[j]=trans_end
    # Include idle/standby energy of every machine until the last job of the batch is complete.
    for m in range(N_MACH):
        gap=max(0.,float(np.max(job_final))-avail[m])
        if cfg["energy_management"] and gap>=STANDBY_AFTER:
            energy["idle"]+=(STANDBY_AFTER*P_IDLE+(gap-STANDBY_AFTER)*P_STANDBY)/60
        else:
            energy["idle"]+=gap*P_IDLE/60
    for m in range(N_MACH):
        intervals=[(max(0,st),min(SHIFT,en)) for st,en,_ in machine_down[m] if en>0 and st<SHIFT]
        down_clip=sum(max(0,b-a) for a,b in intervals)
        machine_rows.append({
            "replication":rep,"seed":SEED+(rep-1),"config_id":cfg["config_id"],"machine_id":m+1,"stage":m//2+1,
            "health_final":health[m],"last_available_min":avail[m],"processing_min":machine_proc[m],
            "setup_min":machine_setup[m],"quality_time_min":machine_quality[m],"waiting_min":machine_wait[m],
            "preventive_min":machine_maint[m],"repair_min":machine_repair[m],"downtime_within_shift_min":down_clip,
            "availability_pct":100*(SHIFT-down_clip)/SHIFT,
            "busy_share_of_batch_time_pct":100*(machine_proc[m]+machine_setup[m]+machine_quality[m])/float(np.max(job_final))
        })
    down_all=sum(x[8] for x in down_rows); down_shift=sum(overlap(x[6],x[7]) for x in down_rows)
    proc_shift=sum(overlap(r["process_start"],r["process_end"]) for r in op_rows)
    setup_shift=sum(overlap(r["setup_start"],r["setup_end"]) for r in op_rows)
    quality_shift=sum(overlap(r["process_end"],r["operation_completion"]) for r in op_rows)
    completed=int(np.sum(job_final<=SHIFT))
    energy_total=sum(energy.values())
    run={
        "replication":rep,"seed":SEED+(rep-1),"config_id":cfg["config_id"],**cfg,
        "jobs_released":N_JOBS,"jobs_completed_by_shift":completed,"throughput_jobs_per_shift":completed,
        "makespan_min":float(np.max(job_final)),"mean_tardiness_min":float(np.mean(job_tardy)),
        "total_tardiness_min":float(np.sum(job_tardy)),
        "process_defects":int(job_defect.sum()),"process_defect_rate_pct":100*job_defect.mean(),
        "escaped_defects":int(job_escape.sum()),"escaped_defect_rate_pct":100*job_escape.mean(),
        "failures":counts["failures"],"preventive_actions":counts["preventive_actions"],
        "downtime_all_min":down_all,"downtime_within_shift_min":down_shift,
        "availability_pct":100*(1-down_shift/(N_MACH*SHIFT)),
        "utilisation_pct":100*(proc_shift+setup_shift+quality_shift)/(N_MACH*SHIFT),
        **{f"energy_{k}_kwh":v for k,v in energy.items()},
        "total_energy_kwh":energy_total,"energy_per_released_job_kwh":energy_total/N_JOBS,
        "total_transport_wait_min":counts["transport_wait"],
        "total_buffer_wait_min":sum(r["buffer_wait_min"] for r in op_rows),
        "total_setup_min":float(machine_setup.sum()),"mean_health_end":float(health.mean())
    }
    return run,op_rows,down_rows,machine_rows

def main(output_dir="shopfloor_factorial_output"):
    os.makedirs(output_dir,exist_ok=True)
    configs=[]
    for bits in itertools.product([0,1],repeat=5):
        c={"config_id":"".join(map(str,bits))}
        c.update(dict(zip(factors,bits)))
        configs.append(c)
    all_runs=[]; all_ops=[]; all_down=[]; all_machines=[]
    for ci,cfg in enumerate(configs,1):
        for rep in range(1,N_REP+1):
            exo=make_exogenous(rep-1)
            run,ops,downs,machines=simulate_v2(cfg,rep,exo)
            all_runs.append(run); all_ops.extend(ops); all_down.extend(downs); all_machines.extend(machines)
        print(f"Completed configuration {ci}/32: {cfg['config_id']}")
    runs=pd.DataFrame(all_runs)
    ops=pd.DataFrame(all_ops)
    downs=pd.DataFrame(all_down,columns=["replication","config_id","machine_id","stage","job_id","downtime_type","start_min","end_min","duration_min"])
    machines=pd.DataFrame(all_machines)
    configs_df=pd.DataFrame(configs)
    # Factorial main effects use common random-number replication blocks.
    outcomes=["throughput_jobs_per_shift","makespan_min","process_defect_rate_pct",
              "escaped_defect_rate_pct","failures","downtime_all_min",
              "availability_pct","total_energy_kwh","total_transport_wait_min"]
    rows=[]
    for outcome in outcomes:
        local=[]
        for factor in factors:
            contrasts=[]
            for rep in range(1,N_REP+1):
                block=runs[runs.replication==rep]
                contrasts.append(block.loc[block[factor]==1,outcome].mean()-
                                 block.loc[block[factor]==0,outcome].mean())
            a=np.asarray(contrasts); mean=a.mean()
            se=a.std(ddof=1)/np.sqrt(N_REP)
            ci=stats.t.interval(.95,N_REP-1,loc=mean,scale=se) if se>0 else (mean,mean)
            p=stats.ttest_1samp(a,0).pvalue if a.std(ddof=1)>0 else (0.0 if mean!=0 else 1.0)
            local.append([factor,outcome,mean,ci[0],ci[1],p])
        adj=multipletests([x[5] for x in local],method="holm")[1]
        rows.extend([x+[float(pa)] for x,pa in zip(local,adj)])
    effects=pd.DataFrame(rows,columns=["factor","outcome","effect","CI95_low","CI95_high","p_raw","p_holm"])
    # Save run, machine, job-stage and interval-level records.
    runs.to_csv(os.path.join(output_dir,"run_level_results.csv"),index=False)
    machines.to_csv(os.path.join(output_dir,"machine_level_metrics.csv"),index=False)
    downs.to_csv(os.path.join(output_dir,"downtime_intervals.csv.gz"),index=False,
                 compression={"method":"gzip","compresslevel":1})
    for stage in range(1,N_STAGES+1):
        ops.loc[ops.stage==stage].to_csv(
            os.path.join(output_dir,f"job_operation_events_stage{stage}.csv.gz"),
            index=False,compression={"method":"gzip","compresslevel":1})
    j=ops.loc[ops.stage==N_STAGES].sort_values(["config_id","replication","job_id"])
    pd.DataFrame({"replication":j.replication,"seed":j.seed,"config_id":j.config_id,"job_id":j.job_id,"release_time":j.release_time,
        "completion_time_min":j.operation_completion,"process_defect":j.job_defect_so_far,"escaped_defect":j.escaped_defect.astype(int),
        "due_date_min":j.release_time+DUE_ALLOWANCE,"completed_by_shift":(j.operation_completion<=SHIFT).astype(int),
        "tardiness_min":np.maximum(0.,j.operation_completion-j.release_time-DUE_ALLOWANCE)}).to_csv(
        os.path.join(output_dir,"job_level_outcomes.csv.gz"),index=False)
    effects.to_csv(os.path.join(output_dir,"factorial_main_effects.csv"),index=False)
    configs_df.to_csv(os.path.join(output_dir,"factorial_design.csv"),index=False)
    print("Simulation complete:",len(runs),"runs;",len(ops),"job-stage records;",len(downs),"downtime intervals.")
    print(runs.groupby("config_id")[["throughput_jobs_per_shift","total_energy_kwh",
          "escaped_defect_rate_pct","failures","downtime_all_min"]].mean().round(3).to_string())

if __name__=="__main__":
    main()
