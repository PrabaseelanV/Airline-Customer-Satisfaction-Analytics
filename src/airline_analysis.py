"""Reproduce the Group 27 survey analysis and audit the archived cleaned file.

No passenger-level data are written by this program. All exported tables are
aggregate results. Source CSVs and the optional cleaned CSV are supplied
locally by the user.
"""
from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
SERVICES=[
    "Inflight wifi service","Departure/Arrival time convenient","Ease of Online booking","Gate location",
    "Food and drink","Online boarding","Seat comfort","Inflight entertainment","On-board service",
    "Leg room service","Baggage handling","Checkin service","Inflight service","Cleanliness"]
DEP="Departure Delay in Minutes"
ARR="Arrival Delay in Minutes"
TARGET="satisfaction_binary"
BASE=["Gender","Customer Type","Age","Type of Travel","Class","Flight Distance",*SERVICES,DEP,ARR,"satisfaction"]
CLASSES=["Business","Eco Plus","Eco"]
TABLES=["cleaning_audit","class_satisfaction","delay_satisfaction","service_associations","service_rating_gaps","segment_satisfaction","delay_distributions","wifi_zero_sensitivity"]

def engineer(raw):
    """Replicate the observed cleaning, not the unverified prose description."""
    required=set(BASE)
    if not required.issubset(raw):raise ValueError("Missing source columns: "+str(required-set(raw)))
    raw=raw.copy()
    if "id" in raw and (raw.id.isna().any() or raw.id.duplicated().any()):raise ValueError("Missing or duplicate raw source ID")
    labels=raw.satisfaction.dropna().unique()
    if not set(labels).issubset({"satisfied","neutral or dissatisfied"}):raise ValueError("Unexpected satisfaction labels")
    d=raw[BASE].dropna(subset=["satisfaction",ARR]).reset_index(drop=True).copy()
    if d.isna().any().any():raise ValueError("Unexpected missing values; inspect before imputation")
    if not set(d.Class).issubset(CLASSES):raise ValueError("Unexpected class")
    numeric=["Age","Flight Distance",*SERVICES,DEP,ARR]
    if not np.isfinite(d[numeric].to_numpy(dtype=float)).all():raise ValueError("Nonfinite value")
    if (d[[DEP,ARR]]<0).any().any():raise ValueError("Negative delay")
    if not ((d[SERVICES]>=0)&(d[SERVICES]<=5)&(d[SERVICES]%1==0)).all().all():
        raise ValueError("Unexpected service rating")
    d[TARGET]=d.satisfaction.eq("satisfied").astype(int)
    d["Total_Delay"]=d[DEP]+d[ARR]
    d["Delay_Flag"]=d.Total_Delay.gt(0).astype(int)
    return d

def read_inputs(train,test,cleaned=None):
    a=pd.read_csv(train); b=pd.read_csv(test)
    raw=pd.concat([a,b],ignore_index=True)
    d=engineer(raw)
    match=None
    if cleaned:
        # The supplied .xls extension is actually comma-separated text.
        archived=pd.read_csv(cleaned)
        pd.testing.assert_frame_equal(d,archived[d.columns],check_dtype=False,check_exact=True)
        match=True
    audit=pd.DataFrame([
        ("train_rows",len(a)),("test_rows",len(b)),("combined_rows",len(raw)),
        ("missing_satisfaction",int(raw.satisfaction.isna().sum())),
        ("missing_arrival_delay",int(raw[ARR].isna().sum())),
        ("missing_service_ratings",int(raw[SERVICES].isna().sum().sum())),
        ("rows_removed",len(raw)-len(d)),("cleaned_rows",len(d)),
        ("duplicate_source_ids",int(raw.id.duplicated().sum()) if "id" in raw else np.nan),
        ("archived_cleaned_exact_match",int(match) if match is not None else np.nan),
        ("max_departure_delay_minutes",float(d[DEP].max())),
        ("max_arrival_delay_minutes",float(d[ARR].max())),
        ("max_total_delay_minutes",float(d.Total_Delay.max())),
        ("wifi_zero_count",int(d["Inflight wifi service"].eq(0).sum())),
    ],columns=["metric","value"])
    return d,audit

def rate_row(d):
    n=len(d); sat=int(d[TARGET].sum())
    return dict(n=n,satisfied=sat,rate_pct=100*sat/n if n else np.nan)

def compute(d,audit):
    classes=[]; delay=[]; associations=[]; gaps=[]; segments=[]; dist=[]; wifi=[]
    for name,g in [("Overall",d),*((k,d.loc[d.Class.eq(k)]) for k in CLASSES)]:
        classes.append(dict(cabin=name,**rate_row(g)))
        for flag,sub in g.groupby("Delay_Flag"):
            delay.append(dict(cabin=name,delay_flag=int(flag),**rate_row(sub)))
        for field in SERVICES+["Total_Delay","Delay_Flag",DEP,ARR,"Flight Distance"]:
            associations.append(dict(cabin=name,variable=field,pearson_r=g[field].corr(g[TARGET]),n=len(g)))
        for s in SERVICES:
            r=g.groupby(TARGET)[s].mean()
            gaps.append(dict(cabin=name,service=s,mean_rating=g[s].mean(),mean_satisfied=r.get(1,np.nan),mean_neutral_or_dissatisfied=r.get(0,np.nan),gap_satisfied_minus_other=r.get(1,np.nan)-r.get(0,np.nan),zero_count=int(g[s].eq(0).sum())))
        h=g.copy()
        h["Age_Group"]=pd.cut(h.Age,[-np.inf,25,40,60,np.inf],right=False,labels=["<25","25–39","40–59","60+"])
        # Explicit new definition; original report did not specify distance cutoffs.
        h["Distance_Group"]=pd.cut(h["Flight Distance"],[-np.inf,1000,2500,np.inf],right=False,labels=["<1000","1000–2499","2500+"])
        for col in ["Age_Group","Gender","Customer Type","Type of Travel","Distance_Group"]:
            for k,sub in h.groupby(col,observed=True):
                segments.append(dict(cabin=name,dimension=col,segment=str(k),**rate_row(sub)))
        for col in [DEP,ARR,"Total_Delay"]:
            x=g[col]
            dist.append(dict(cabin=name,variable=col,n=len(x),mean=x.mean(),median=x.median(),p95=x.quantile(.95),p99=x.quantile(.99),maximum=x.max(),fraction_zero=x.eq(0).mean()))
        w=g["Inflight wifi service"]; nonzero=g.loc[w.ne(0)]; zero=g.loc[w.eq(0)]
        wifi.append(dict(cabin=name,n_all=len(g),n_wifi_zero=len(zero),n_wifi_rated=len(nonzero),
                         zero_satisfaction_pct=rate_row(zero)["rate_pct"],
                         pearson_r_zero_retained=w.corr(g[TARGET]),
                         pearson_r_zero_excluded=nonzero["Inflight wifi service"].corr(nonzero[TARGET])))
    return dict(cleaning_audit=audit,class_satisfaction=pd.DataFrame(classes),delay_satisfaction=pd.DataFrame(delay),
                service_associations=pd.DataFrame(associations),service_rating_gaps=pd.DataFrame(gaps),
                segment_satisfaction=pd.DataFrame(segments),delay_distributions=pd.DataFrame(dist),wifi_zero_sensitivity=pd.DataFrame(wifi))

def verify_reference(t):
    audit=t["cleaning_audit"].set_index("metric").value
    for key,value in [("train_rows",103904),("test_rows",25976),("combined_rows",129880),("missing_arrival_delay",393),
                      ("missing_service_ratings",0),("cleaned_rows",129487),("max_total_delay_minutes",3176)]:
        if audit[key]!=value:raise AssertionError(f"Source audit mismatch: {key}")
    ref={"Overall":(129487,56262),"Business":(61990,43050),"Eco Plus":(9380,2310),"Eco":(58117,10902)}
    c=t["class_satisfaction"].set_index("cabin")
    for name,(n,sat) in ref.items():
        if (c.loc[name,"n"],c.loc[name,"satisfied"])!=(n,sat):raise AssertionError(f"Class total mismatch {name}")
        if not np.isclose(c.loc[name,"rate_pct"],100*sat/n,rtol=0,atol=1e-8):raise AssertionError(f"Rate mismatch {name}")
    d=t["delay_satisfaction"]
    for name,g in d.groupby("cabin"):
        if g.n.sum()!=c.loc[name,"n"] or g.satisfied.sum()!=c.loc[name,"satisfied"]:raise AssertionError(f"Delay totals mismatch {name}")
    print("Verified source counts, cleaned totals, exact class counts and delay subgroup reconciliation.")

def make_figures(t,out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import PercentFormatter
    out.mkdir(parents=True,exist_ok=True)
    plt.rcParams.update({"font.size":10.5,"axes.spines.top":False,"axes.spines.right":False,"axes.titleweight":"bold","text.color":"#17304b","axes.labelcolor":"#34485b"})
    c=t["class_satisfaction"].set_index("cabin")
    names=["Business","Eco Plus","Eco"]
    labels=["Business","Economy Plus","Economy"]
    colors=["#067587","#5d8eb4","#b57552"]
    fig,ax=plt.subplots(figsize=(8.5,4.6))
    bars=ax.bar(labels,c.loc[names,"rate_pct"],color=colors,width=.55)
    for b,v,n in zip(bars,c.loc[names,"rate_pct"],c.loc[names,"n"]):
        ax.text(b.get_x()+b.get_width()/2,v+1.5,f"{v:.2f}%",ha="center",weight="bold")
        ax.text(b.get_x()+b.get_width()/2,v/2,f"n = {n:,}",ha="center",color="white",weight="bold")
    ax.axhline(c.loc["Overall","rate_pct"],ls="--",color="#536778",label=f"Overall: {c.loc['Overall','rate_pct']:.2f}%")
    ax.set(title="Passenger satisfaction differs sharply across cabin classes",ylabel="Satisfied survey responses (%)",ylim=(0,83))
    ax.yaxis.set_major_formatter(PercentFormatter(100));ax.grid(axis="y",alpha=.15);ax.legend(frameon=False,loc="upper right")
    fig.tight_layout();fig.savefig(out/"satisfaction_by_class.png",dpi=180);plt.close(fig)
    d=t["delay_satisfaction"].pivot(index="cabin",columns="delay_flag",values="rate_pct").loc[names]
    fig,ax=plt.subplots(figsize=(8.5,4.3));x=np.arange(3);w=.32
    for flag,col,lab,offset in [(0,"#067587","No recorded delay",-w/2),(1,"#b57552","Any recorded delay",w/2)]:
        bars=ax.bar(x+offset,d[flag],w,color=col,label=lab)
        ax.bar_label(bars,fmt="%.1f%%",padding=3,fontsize=10)
    ax.set(xticks=x,xticklabels=labels,ylim=(0,85),ylabel="Satisfied survey responses (%)",title="Delay is associated with lower satisfaction in every cabin")
    ax.yaxis.set_major_formatter(PercentFormatter(100));ax.legend(frameon=False,loc="upper right");ax.grid(axis="y",alpha=.15)
    fig.tight_layout();fig.savefig(out/"delay_satisfaction_by_class.png",dpi=180);plt.close(fig)
    a=t["service_associations"].query("variable in @SERVICES").pivot(index="variable",columns="cabin",values="pearson_r")
    a=a.loc[a["Overall"].sort_values(ascending=False).index,names]
    fig,ax=plt.subplots(figsize=(8.2,6.6));im=ax.imshow(a.values,cmap="RdBu_r",vmin=-.55,vmax=.55,aspect="auto")
    ax.set(xticks=range(3),xticklabels=labels,yticks=range(len(a)),yticklabels=a.index,title="Service-rating associations vary by cabin")
    for i in range(len(a)):
        for j in range(3):
            v=a.iloc[i,j];ax.text(j,i,f"{v:.2f}",va="center",ha="center",color="white" if abs(v)>.35 else "#172d3b",fontsize=9)
    fig.colorbar(im,ax=ax,label="Pearson r with binary satisfaction",shrink=.75)
    fig.tight_layout();fig.savefig(out/"service_associations.png",dpi=180);plt.close(fig)
    wif=t["wifi_zero_sensitivity"].set_index("cabin").loc[names]
    fig,ax=plt.subplots(figsize=(8.4,4.3));x=np.arange(3);w=.32
    for col,clr,lab,offset in [("pearson_r_zero_retained","#788c9c","All recorded scores",-w/2),("pearson_r_zero_excluded","#067587","Exclude Wi-Fi score 0",w/2)]:
        bars=ax.bar(x+offset,wif[col],w,color=clr,label=lab);ax.bar_label(bars,fmt="%.2f",padding=3)
    ax.set(xticks=x,xticklabels=labels,ylim=(0,.82),ylabel="Pearson r with binary satisfaction",title="Wi-Fi association is sensitive to not-applicable score coding")
    ax.legend(frameon=False,loc="upper left");ax.grid(axis="y",alpha=.15);fig.tight_layout();fig.savefig(out/"wifi_zero_sensitivity.png",dpi=180);plt.close(fig)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--train",type=Path);ap.add_argument("--test",type=Path)
    ap.add_argument("--cleaned",type=Path,help="Optional archived CSV (even if extension is .xls)")
    ap.add_argument("--output",type=Path,default=ROOT/"reproduced")
    args=ap.parse_args()
    if bool(args.train)!=bool(args.test) or (args.cleaned and not args.train):ap.error("Supply both --train and --test; --cleaned is optional")
    args.output.mkdir(parents=True,exist_ok=True)
    if args.train:
        d,audit=read_inputs(args.train,args.test,args.cleaned)
        tables=compute(d,audit)
        for name,df in tables.items():df.to_csv(args.output/(name+".csv"),index=False,float_format="%.12g")
    else:
        tables={n:pd.read_csv(ROOT/"results"/(n+".csv")) for n in TABLES}
    verify_reference(tables)
    make_figures(tables,args.output/"figures")
    print(tables["class_satisfaction"].to_string(index=False))

if __name__=="__main__":main()
