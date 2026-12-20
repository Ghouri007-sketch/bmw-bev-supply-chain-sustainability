"""[SYNTHETIC] Independent THI scenario. Run with the isolated environment from any directory."""
from pathlib import Path
import os, csv, math, re, hashlib
P=Path(__file__).resolve().parents[1]
import argparse
parser=argparse.ArgumentParser(description='Strict baseline by default. Sensitivity runs export separate CSVs only.')
parser.add_argument('--sensitivity',action='store_true')
parser.add_argument('--inputs',type=Path,help='Optional alternate lock copy for sensitivity runs only')
args=parser.parse_args()
if args.inputs and not args.sensitivity:parser.error('--inputs requires --sensitivity')
D=P/'data'
if args.sensitivity:
    D=D/'sensitivity'
    D.mkdir(exist_ok=True)
C=P/'charts'
C.mkdir(exist_ok=True)
os.environ.setdefault('MPLCONFIGDIR', str(P/'.mplcache'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np
from scipy.optimize import milp, Bounds, LinearConstraint
from PIL import Image

reference=P/'data/assumptions_lock.csv'
lock=args.inputs or reference
if not args.sensitivity and hashlib.sha256(reference.read_bytes()).hexdigest() != 'e816d47d1845772262101fcc03c0fb9f3654daa5dbd06ad3a05315fc90181562':
    raise ValueError('Baseline lock changed. Restore it and use --sensitivity --inputs for scenarios.')
with lock.open(encoding='utf-8',newline='') as h:
    raw=list(csv.DictReader(h))
rows=[r for r in raw if r['status']=='LOCKED']
assert sum(r['status']=='HOLD' for r in raw)==4
assert sum(r['status']=='QUARANTINED' for r in raw)==6
def value(k,unit=None):
    hits=[r['value'] for r in rows if r['parameter']==k and (unit is None or r['unit']==unit)]
    assert len(hits)==1,(k,hits)
    return hits[0]
def num(k):return float(value(k))
def vec(k,u=None):return np.array([float(x) for x in value(k,u).split(' / ')])
def group(prefix):
    return [r['parameter'] for r in rows if r['parameter'].startswith(prefix)]
tag='[SYNTHETIC]'
written=[]
def dump(name,columns,lines,basis):
    dest=D/(name+'.csv')
    hdr=['tag',*columns.split(),'lock_basis']
    def norm(x):
        if isinstance(x,(float,np.floating)):
            assert np.isfinite(x)
            return format(x,'.12g')
        return str(x)
    out=[hdr]+[[tag,*map(norm,line),basis] for line in lines]
    assert len(out)>1 and all(len(r)==len(hdr) and all(t.strip().lower() not in ('','nan','none','inf','-inf','null','na','n/a') for t in r) for r in out),name
    with dest.open('w',encoding='utf-8',newline='') as h:csv.writer(h).writerows(out)
    with dest.open(encoding='utf-8',newline='') as h:assert list(csv.reader(h))==out
    written.append(name)
fu=num('EU annual cohort')
kg=num('Reference vehicle mass')
bom={r['parameter']:float(r['value']) for r in rows if r['group']=='BOM' and r['unit']=='kg/vehicle' and r['parameter']!='Coverage check'}
# [SYNTHETIC] L159–164. Preserve reference kg/kWh in capacity-only sweeps.
capacity=num('NMC 811 pack')
if not math.isfinite(capacity) or capacity<=0:
    raise ValueError('Pack capacity must be positive and finite.')
if args.sensitivity and args.inputs:
    with reference.open(encoding='utf-8',newline='') as h:
        original={r['parameter']:float(r['value']) for r in csv.DictReader(h)
                  if r['parameter']=='NMC 811 pack' or r['group']=='BOM'}
    nominal=original['NMC 811 pack']
    if capacity!=nominal:
        for material in ('Li','Co','Ni Class I feed equivalent','Natural graphite','Mn'):
            if bom[material]!=original[material]:
                raise ValueError('Change either pack kWh or individual active-material masses in one sweep, not both.')
            bom[material]=original[material]*capacity/nominal
total=math.fsum(bom.values())
assert 0<total<=kg
if not args.sensitivity:
    assert len(bom)==12 and math.isclose(total,1494.62,abs_tol=1e-8) and total==num('Coverage check')
dump('bom','material kg_vehicle tonnes_cohort share_vehicle_pct CRM_2020_Y_N flag_source',
     [[k,v,v*fu/1000,100*v/kg,value('2020 CRM '+k),'[DISCLOSED] 2020 CRM '+k] for k,v in bom.items()],'BOM | net installed mass before scrap allowance')
dump('mass_balance','partial_kg_vehicle coverage_pct unmapped_kg_vehicle kg_cohort',
     [[total,100*total/kg,kg-total,total*fu]],'Coverage check | Reference vehicle mass')
profile=vec('Illustrative supply profile')
targets=np.array([num(k) for k in group('CRMA 2030')])
gaps=np.maximum(0,(targets-profile)*[1,1,1,-1])
labels=['Extraction','Processing','Recycling','One supplier country']
dump('crma_screen','dimension hypothetical_pct EU_2030_pct limit gap_pp',
     [[k,p,t,'maximum' if j==3 else 'minimum',g] for j,(k,p,t,g) in enumerate(zip(labels,profile,targets,gaps))],
     'Illustrative supply profile | [DISCLOSED] Art 5 targets. EU level only')

# [SYNTHETIC] Benchmark proxy with constant prices, not a customs filing.
prices=np.array([num(f'CBAM Q{q} 2026') for q in range(1,4)]+[num('Q4 proxy')])
print(f'WARNING [SYNTHETIC] Q4 2026 €{prices[-1]:.2f} proxy pending official EC release on 2027-01-04.')
qshare=num('Quarterly volume share')
assert math.isclose(4*qshare,1)
price=prices.sum()*qshare
threshold=num('Annual cumulative mass exemption ceiling')
def payable_mass(m):
    # [DISCLOSED] L7. Ignore floating-point noise at the exact annual threshold.
    return m if m>threshold and not math.isclose(m,threshold,rel_tol=0,abs_tol=1e-10) else 0
assert threshold==50 and payable_mass(50)==0 and payable_mass(50.01)==50.01 and payable_mass(49)==0
def charge(mass,see,bench,factor,unit_price,origin):
    assert min(mass,see,bench,unit_price,origin)>=0 and 0<=factor<=1
    liable=mass*max(0,see-factor*num('CSCF 2026')*bench)
    gross=liable*unit_price
    if origin>0:
        raise NotImplementedError("Verify Art. 9 credit basis before using non-zero origin price.")
    credit=0.0
    return liable,gross,credit,max(0,gross-credit)
assert charge(1,1,2,1,70,0)[3]==0
assert charge(2,2,1,1,75,0)==(2,150,0,150)
try:
    charge(2,1,0,0,70,100)
except NotImplementedError:
    pass
else:
    raise AssertionError('Unsupported non-zero origin credit')
steel,al=vec('Steel / Al eligible import shares')*[bom['Fe as steel'],bom['Al']]*fu/1000
bf,primary=vec('Baseline BF / primary shares')
cs,cp=vec('Circular steel import / Al primary share')
extra=num('Proposed extra component exposure')
routes=['BF-BOF','Scrap EAF','Primary Al','Secondary Al','Added BF content']
ef=vec('BF / EAF / primary Al / secondary Al')
bm=[num(k) for k in group('Column B')]
assert len(ef)==len(bm)==4 and all(value(k) for k in group('Column B'))
detail=[];summary=[]
for scenario,year,add,circ in [('Baseline',2026,0,False),('2028 upstream only',2028,0,False),('2028 proposal',2028,extra,False),('Circular',2026,0,True),('Full phase-in',2034,0,False)]:
    factor=num('CBAM factor remaining '+str(year))
    sm=cs*bom['Fe as steel']*fu/1000 if circ else steel
    pa=cp if circ else primary
    volumes=[sm*bf,sm*(1-bf),al*pa,al*(1-pa),add]
    mass=sum(volumes)
    assert sm+add<=bom['Fe as steel']*fu/1000 and mass>=0
    agg=np.zeros(4)
    for route,m,e,b in zip(routes,volumes,[*ef,ef[0]],[*bm,bm[0]]):
        for q,p in enumerate(prices,1):
            t=m*qshare
            vals=charge(t if payable_mass(mass) else 0,e,b,factor,p,num('Origin paid'))
            agg+=vals
            detail.append([scenario,year,route,q,t,e,b,factor,p,*vals,vals[-1]/fu])
    assert min(agg)>=0 and math.isclose(agg[-1],sum(x[-2] for x in detail if x[0]==scenario))
    summary.append([scenario,year,mass,factor,price,*agg,agg[-1]/fu])
if not args.sensitivity:
    assert np.allclose([r[2] for r in summary],[540,540,590,160,540])
assert math.isclose(summary[0][-2],summary[0][5]*price)
dump('cbam_detail','scenario year route quarter imported_t SEE_tCO2e_t benchmark_tCO2e_t factor EUR_certificate liable_tCO2e gross_EUR origin_credit_EUR net_EUR EUR_vehicle',detail,'Governance and CBAM | direct emissions | Q4 proxy | component proxy only')
dump('cbam_scenarios','scenario year imported_t factor EUR_certificate liable_tCO2e gross_EUR origin_credit_EUR net_EUR EUR_vehicle',summary,f'CBAM | Q4 €{prices[-1]:.2f} proxy | fixed route benchmarks and prices | 2028 proposal hypothetical')
base,up,proposal,circular,full=[x[-1] for x in summary]
print('CBAM €/vehicle',np.round([base,up,proposal,circular,full],4))

# [SYNTHETIC] Disruption severity is the magnitude of lost contribution over annual EBITDA.
buffer,days=vec('Buffer / operating days')
ebit,cm=vec('EBITDA / contribution')
ramp=num('Recovery ramp')
def loss(d,mit):
    n=max(0,d-buffer-(num('Extra inventory') if mit else 0))
    sub=num('Substitution') if mit else 0
    restored=num('Final recovery')*(min(n,ramp)**2/(2*ramp)+max(0,n-ramp)) if mit else 0
    units=(n-restored)*(1-sub)*fu/days
    cash=-units*cm
    return [d,'Mitigated' if mit else 'Unmitigated upper bound',n,restored,units,cash,cash/fu,100*cash/(fu*ebit)]
shock=vec('Shock durations')
stress=[loss(d,m) for d in shock for m in (False,True)]
if not args.sensitivity:
    assert np.allclose([r[-1] for r in stress[::2]],[-10,-80/3,-60])
assert all(loss(d,False)[-1]<=loss(d,True)[-1]<=0 for d in shock)
dump('disruption','days scenario exposed_days recovery_equivalent_days lost_units EBITDA_EUR EBITDA_EUR_vehicle EBITDA_pct',stress,'Resilience | 100% uncovered sales lost in upper bound. Mitigation costs excluded')
print('EBITDA %',np.round([r[-1] for r in stress],2))

# [SYNTHETIC] Four fixed-charge sites and twelve integer shipment variables.
hubs=['Bavaria','Ruhr','Rotterdam','CEE']
regions=['South','West','East']
dist=np.vstack([vec('Distances '+h) for h in hubs])
dem=vec('Return demand south / west / east')
cap=vec('Bavaria / Ruhr / Rotterdam / CEE capacity')
fixed=vec('Annual fixed costs in same order')*1000
rate=num('Transport rate')
obj=np.r_[fixed,(dist*rate).ravel()]
bal=np.c_[np.zeros((3,4)),np.tile(np.eye(3),(1,4))]
lim=np.c_[-np.diag(cap),np.kron(np.eye(4),np.ones((1,3)))]
fit=milp(obj,integrality=np.ones(16),bounds=Bounds(np.zeros(16),np.r_[np.ones(4),np.repeat(cap,3)]),
         constraints=[LinearConstraint(bal,dem,dem),LinearConstraint(lim,-np.inf,0)],options={'mip_rel_gap':0})
assert fit.success and fit.status==0 and fit.mip_gap<1e-8 and np.allclose(fit.x,np.rint(fit.x))
y=np.rint(fit.x[:4]).astype(int)
x=np.rint(fit.x[4:]).astype(int).reshape(4,3)
assert np.all((y==0)|(y==1)) and (x>=0).all() and (x.sum(0)==dem).all() and (x.sum(1)<=cap*y).all()
travel=(x*dist*rate).sum(1)
assert math.isclose(fit.fun,sum(travel+fixed*y))
dump('hub_flows','site region distance_km packs freight_EUR',[[h,r,dist[i,j],x[i,j],x[i,j]*dist[i,j]*rate] for i,h in enumerate(hubs) for j,r in enumerate(regions)],'Hub | integer MILP')
dump('hub_selection','site open installed_capacity used_packs fixed_EUR freight_EUR total_EUR',[[h,y[i],cap[i]*y[i],x[i].sum(),fixed[i]*y[i],travel[i],fixed[i]*y[i]+travel[i]] for i,h in enumerate(hubs)],'Hub | annual pilot. Independent prior fleet')
dump('hub_totals','annual_packs available_slots fixed_EUR freight_EUR annual_EUR EUR_returned_pack EUR_new_vehicle_allocation optimality_gap',
     [[dem.sum(),cap@y,fixed@y,travel.sum(),fit.fun,fit.fun/dem.sum(),fit.fun/fu,fit.mip_gap]],
     'Hub | prior fleet annual network cost allocated to EU annual cohort for comparison only')
print('MILP',y,fit.fun,x.sum(1))
criteria=[k[5:] for k in group('Pair ')]
matrix=np.array([vec('Pair '+k) for k in criteria])
assert np.allclose(matrix+matrix.T,1-np.eye(6)) and np.isin(matrix,[0,.5,1]).all()
weights=matrix.sum(1)/matrix.sum()
assert math.isclose(math.fsum(weights),1.0,abs_tol=1e-12) and np.allclose(weights,[num('Weight '+k) for k in criteria])
scores=np.array([vec('Scores '+h) for h in hubs])
assert np.all((scores>=1)&(scores<=10))
utility=scores@weights
dump('heinen_matrix','criterion transport labor permits renewable proximity ecosystem points weight',[[k,*row,sum(row),w] for k,row,w in zip(criteria,matrix,weights)],'Heinen | [DISCLOSED] THI S03 p. 29 | synthetic preferences')
dump('hub_utility','site transport labor permits renewable proximity ecosystem utility_10 rank',[[h,*s,v,1+sum(utility>v)] for h,s,v in zip(hubs,scores,utility)],'Heinen | independent of financial optimum')
print('Utility',utility)

# [SYNTHETIC] Rates per physical tonne, with air billed on chargeable mass.
modes=['Ocean','Rail','Road','Air']
key='Ocean / rail / road / air'
flat=vec(key,'€/t-km')
km=vec(key+' lanes')
transit=vec(key,'days')
carbon=np.array([num(k) for k in modes])
fx=num('FX EUR per USD')
load=num('Rail and truck payload')
length,width,height,actual=vec('Air parcel')
volume=length*width*height/num('Air divisor')
chargeable=max(actual,volume)
lane=np.array([flat[0]*km[0],num('Rail China Europe')*fx/load,num('Truck China Germany')*fx/load,
               num('Air HK Europe')*fx*1000*chargeable/actual])
effective=lane/km
ratios=flat/effective
def pareto(i):
    return not any(effective[j]<=effective[i] and carbon[j]<=carbon[i] and (effective[j]<effective[i] or carbon[j]<carbon[i]) for j in range(4))
dump('freight_lanes','mode distance_km days flat_EUR_tkm effective_EUR_tkm flat_over_lane gCO2_tkm EUR_t kgCO2_t parcel_EUR parcel_kgCO2 pareto_intensity',
     [[k,km[i],transit[i],flat[i],effective[i],ratios[i],carbon[i],lane[i],carbon[i]*km[i]/1000,lane[i]*actual/1000,carbon[i]*km[i]*actual/1e6,pareto(i)] for i,k in enumerate(modes)],
     'Freight | THI Combined SCM pp. 146, 148, 150 | full-load allocated rates | ocean flat proxy | indicative lanes differ')
dump('freight_units','service pallet_slots_or_parcel_count physical_kg billed_kg EUR_shipment',
     [['Air parcel',1,actual,chargeable,chargeable*num('Air HK Europe')*fx],
      ['Ocean LCL allocation',1,actual,actual,lane[0]*actual/1000*num('LCL premium')],
      ['Ocean FCL FEU',num('FEU'),load*1000,load*1000,lane[0]*load],
      ['Ocean FCL TEU equivalent',num('TEU'),load*1000*num('TEU')/num('FEU'),load*1000*num('TEU')/num('FEU'),lane[0]*load*num('TEU')/num('FEU')],
      ['Rail FEU',num('FEU'),load*1000,load*1000,lane[1]*load],
      ['Road FTL',num('Euro-Trailer'),load*1000,load*1000,lane[2]*load]],
     'Freight | TEU scaled by pallet slots | FCL weight proxy | generic cargo only')
break_even=num('Rail China Europe')*fx/(km[1]*effective[0])
dump('freight_sensitivity','payload_t rail_EUR_tkm ocean_EUR_tkm rail_minus_ocean rail_equal_cost_payload_t',
     [[p,num('Rail China Europe')*fx/(km[1]*p),effective[0],num('Rail China Europe')*fx/(km[1]*p)-effective[0],break_even] for p in (12,break_even,load,24)],
     'Rail China Europe | FX EUR per USD | Rail and truck payload range | ocean flat proxy held fixed')
print('Flat / lane',ratios,'Rail break-even',break_even)
ib,ob=vec('Inbound / outbound inventory basis')
inbound=[lane[0]*num('Inbound sea cargo'),*vec('Inbound packaging / customs / storage'),ib*num('Capital rate')*transit[0]/365]
outbound=[flat[2]*num('EU delivery distance')*kg/1000,*vec('EU outbound packaging / customs / storage'),ob*num('Capital rate')*num('EU outbound days')/365]
tlc=[]
for name,vals in [('Inbound',inbound),('Outbound',outbound),('Combined',np.add(inbound,outbound))]:
    for k,v in zip(['Freight','Packaging','Customs','Storage','Capital','Total'],[*vals,sum(vals)]):tlc.append([name,k,v,v*fu])
dump('landed_cost','leg item EUR_vehicle EUR_cohort',tlc,'TLC | incremental logistics only. Purchase basis and CBAM excluded. FX, political disruption, lead time and lost sales separate risks.')
print('TLC',sum(inbound),sum(outbound),sum(inbound+outbound))
axes=re.split(r'\d+\. ',value('NRM axes'))[1:]
current=vec('Current axes')
target=vec('2030 axes')
mat=vec('Current and target')
assert len(axes)==len(current)==len(target)==8 and np.all((np.r_[current,target]>=1)&(np.r_[current,target]<=10)) and np.all((mat>=1)&(mat<=5))
dump('nrm_scores','axis current target_2030 delta',[[k.strip(),v,w,w-v] for k,v,w in zip(axes,current,target)],'NRM | illustrative judgments | [DISCLOSED] THI 04 p. 19')
dump('maturity','scenario degree descriptor',[[k,v,value('Maturity ladder').split(' | ')[int(v)-1]] for k,v in zip(['Current','2030 target'],mat)],'Maturity | illustrative judgments | [DISCLOSED] THI S05 p. 22')
# [SYNTHETIC] Side-by-side controls. These rows never feed the locked decisions.
front=sorted([i for i in range(4) if pareto(i)],key=lambda i:effective[i])
assert len(front)>=1
if not args.sensitivity:assert front==[1]
distance_rows=[]
def lane_control(i,case,distance,cost,scope):
    intensity=cost/distance
    equal=cost*load/(distance*effective[0]) if i==1 else 'not applicable'
    distance_rows.append([modes[i],case,distance,cost,intensity,flat[i]/intensity,equal,
                          distance*carbon[i]/1000,scope])
for i in range(4):
    lane_control(i,'Reference',km[i],lane[i],'Input route and billing')
# [DISCLOSED] Natural resource managment/Combined SCM.pdf pp. 148, 150.
for i,quote,unit in [(1,'Rail China Europe',.60),(2,'Truck China Germany',1.60)]:
    lane_control(i,'Implied distance',num(quote)/unit,lane[i],f'Total divided by USD {unit:.2f} per equipment-km')
lane_control(3,'Actual weight only',km[3],lane[3]*actual/chargeable,'Volumetric uplift excluded')
dump('freight_distance_audit','mode case km EUR_t EUR_tkm flat_over_lane rail_break_even_t kgCO2_t assumption',
     distance_rows,'Diagnostic | [DISCLOSED] Natural resource managment/Combined SCM.pdf pp. 146, 148, 150 | fixed USD quotes')
# [SYNTHETIC] Enumerate site sets, optimizing integral flows for each feasible set.
from itertools import product
def portfolios(multiplier=1,ceiling=1):
    limits=cap.copy()
    limits[0]=math.floor(limits[0]*ceiling)
    result=[]
    for opened in product([0,1],repeat=len(hubs)):
        available=limits*np.array(opened)
        if available.sum()<dem.sum():continue
        solution=milp(dist.ravel()*rate*multiplier,integrality=np.ones(dist.size),
                      bounds=Bounds(0,np.repeat(available,3)),
                      constraints=[LinearConstraint(bal[:,4:],dem,dem),LinearConstraint(lim[:,4:],-np.inf,available)],
                      options={'mip_rel_gap':0})
        assert solution.success and solution.mip_gap<1e-8
        flows=np.rint(solution.x).astype(int).reshape(dist.shape)
        assert np.allclose(flows,solution.x.reshape(dist.shape)) and (flows>=0).all()
        assert (flows.sum(0)==dem).all() and (flows.sum(1)<=available).all()
        result.append((float(fixed@opened+solution.fun),'+'.join(h for h,on in zip(hubs,opened) if on),
                       available.sum()-dem.sum(),available[0],*flows.sum(1)))
    return sorted(result)
reference=portfolios()
assert math.isclose(reference[0][0],fit.fun,abs_tol=1e-6)
portfolio_rows=[]
for case,mult,ceiling,options in [('Reference',1,1,reference),('ADR +25%',1.25,1,portfolios(1.25)),
                                  ('ADR +50%',1.50,1,portfolios(1.5)),('Bavaria cap 85%',1,.85,portfolios(1,.85))]:
    for rank,(cost,sites,spare,bav,*loads) in enumerate(options[:2],1):
        diff=cost-reference[0][0]
        portfolio_rows.append([case,rank,sites,mult*rate,cost,diff,100*diff/reference[0][0],spare,
                               spare-reference[0][2],bav,*loads])
dump('hub_sensitivity_audit','case rank sites EUR_pack_km EUR_year delta_EUR delta_pct spare delta_spare Bavaria_allowed Bavaria_used Ruhr_used Rotterdam_used CEE_used',
     portfolio_rows,'Diagnostic | reoptimized annual portfolios vs reference optimum | ADR surcharges hypothetical')
diagnostics=[]
def note(topic,case,v,unit,source):
    diagnostics.append([topic,case,v,unit,source])
equal_scores=scores.mean(axis=1)
for h,u,v in zip(hubs,utility,equal_scores):
    note('Heinen',h+' original',u,'points','Pairwise weights')
    note('Heinen',h+' equal',v,'points','Six equal weights')
note('Heinen',criteria[-1],weights[-1]*100,'%','Last criterion loses every pair. No independent influence.')
note('TLC','Implied value density',ib/num('Inbound sea cargo'),'EUR/t','If entire inbound basis assigned to ocean cargo')
for divisor in [365,days]:
    note('TLC',f'Buffer only on {divisor:g} days',ib*num('Capital rate')*buffer/divisor,'EUR/vehicle','Incremental only if distinct from transit stock')
# [DISCLOSED] Commission proposal 17 July 2026, procedure 2026/0212(COD).
proposal_source='[DISCLOSED] https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:52026PC0616 | https://oeil.europarl.europa.eu/oeil/en/procedure-file?reference=2026%2F0212%28COD%29'
for name,factor in [('Enacted',num('CBAM factor remaining 2028')),('COM(2026) 616 proposal',.915)]:
    source=proposal_source if name.startswith('COM') else 'CBAM factor remaining 2028'
    volumes=[steel*bf,steel*(1-bf),al*primary,al*(1-primary)]
    in_scope=payable_mass(sum(volumes))>0
    annual=np.sum([charge(t if in_scope else 0,e,b,factor,price,num('Origin paid')) for t,e,b in zip(volumes,ef,bm)],axis=0)
    if name=='Enacted':assert math.isclose(annual[-1]/fu,up)
    for result,unit in [(factor,'remaining fraction'),(annual[0],'tCO2e after deduction'),(annual[-1]/fu,'EUR/vehicle')]:
        note('CBAM 2028 upstream only',name,result,unit,source)
dump('phase1_sensitivity_audit','topic case value unit evidence',diagnostics,'Diagnostic only | see hub_sensitivity_audit and freight_distance_audit')
if args.sensitivity:
    print('Sensitivity CSVs only. Baseline charts and tables untouched.',D)
    raise SystemExit(0)


# [SYNTHETIC] Figures use the same in-memory values as the CSVs.
ink='#132F46';teal='#007D75';blue='#3066AD';red='#B64927';muted='#475F73';grid='#D7E1E9'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,
                     'axes.spines.left':False,'axes.spines.bottom':False,'axes.labelcolor':ink,'text.color':ink,
                     'xtick.color':muted,'ytick.color':muted,'xtick.major.size':0,'ytick.major.size':0,'axes.axisbelow':True})
def canvas(n,title,subtitle):
    fig=plt.figure(figsize=(12,7),facecolor='white')
    fig.text(.055,.939,f'NRM    /    EU ELECTRIC SUV STUDY                                       [SYNTHETIC]    •    {n:02d} / 05',color=teal,fontsize=10,weight='bold')
    fig.text(.055,.872,title,fontsize=21,weight='bold')
    fig.text(.055,.818,subtitle,color=muted,fontsize=11)
    return fig
def finish(fig,name,note):
    fig.add_artist(plt.Line2D([.055,.945],[.104,.104],transform=fig.transFigure,color=grid))
    fig.text(.055,.052,note,fontsize=9,color=muted)
    fig.savefig(C/(name+'.png'),dpi=220,facecolor='white')
    plt.close(fig)
def tidy(ax,axis='y'):
    ax.grid(axis=axis,color=grid,linewidth=.8)
fig=canvas(1,'Material mass and EU supply benchmarks',f'{total:,.2f} kg of installed materials per vehicle   •   {100*total/kg:.2f}% coverage   •   Yield losses excluded')
ax=fig.add_axes([.14,.205,.355,.50])
items=sorted(bom.items(),key=lambda z:z[1],reverse=True)
ax.barh(range(12),[v for k,v in items],left=0,color=[teal if value('2020 CRM '+k)=='Y' else blue for k,v in items],height=.62)
ax.set_xscale('log');ax.set_xlim(.006,4500);ax.invert_yaxis()
ax.set_yticks(range(12),['Steel' if k=='Fe as steel' else 'Ni' if k.startswith('Ni ') else k for k,v in items])
ax.set_xticks([.01,.1,1,10,100,1000],['0.01','0.1','1','10','100','1,000'])
for j,(k,v) in enumerate(items):ax.text(v*1.17,j,f'{v:g}',va='center',fontsize=9)
tidy(ax,'x');ax.set_xlabel('kg per vehicle   /   logarithmic scale',labelpad=9)
fig.text(.055,.745,'01   Installed mass',weight='bold',fontsize=13)
fig.text(.566,.745,'02   Hypothetical EU supply profile',weight='bold',fontsize=13)
ax=fig.add_axes([.57,.246,.36,.395])
for j,(k,p,t,g) in enumerate(zip(labels,profile,targets,gaps)):
    ax.barh(j,p,color=blue,height=.28)
    ax.plot([t,t],[j-.18,j+.18],color=red,lw=3)
    ax.text(0,j-.28,k+'   '+str(int(p))+'%',fontsize=10,weight='bold')
    ax.text(100,j-.28,f'{g:g} pp '+('over' if j==3 else 'short'),ha='right',color=red)
ax.set_ylim(3.45,-.72);ax.set_xlim(0,100);ax.set_yticks([]);tidy(ax,'x')
ax.set_xlabel('Share of annual EU consumption (%)',labelpad=9)
fig.text(.57,.674,'Red marks show 2030 thresholds of 10, 40, 25 and 65%.',color=red,fontsize=9)
finish(fig,'01_bom_crma','Teal marks 2020 CRM mappings, including borates for B.  [DISCLOSED] CRMA Art. 5 applies at EU level. The profile is illustrative.')
fig=canvas(2,'CBAM exposure rises as free allocation falls',f'Euros per vehicle   •   €{price:.2f} per certificate held constant   •   Q4 2026 proxy   •   Conditional 2028 expansion')
ax=fig.add_axes([.085,.237,.86,.51])
bars=[(0,base,blue),(base,up-base,red),(up,proposal-up,red),(0,proposal,ink),
      (up,proposal-up,teal),(up,full-up,red),(0,full,ink),(0,circular,teal)]
for i,(bottom,v,col) in enumerate(bars):
    ax.bar(i,v,bottom=bottom,width=.66,color=col)
    sign='−' if i==4 else '+' if i in (1,2,5) else ''
    ax.text(i,bottom+v+1.6,f'{sign}€{v:.2f}',ha='center',weight='bold',color=col)
for j,h in enumerate([base,up,proposal,proposal,up,full]):
    ax.plot([j+.33,j+.67],[h,h],color=muted,ls=':')
ax.axvline(6.5,color=grid);ax.set_ylim(0,82);tidy(ax)
ax.set_xticks(range(8),['2026\nbaseline','2028 factor\nchange','Proposed\n+50 t BF','2028 proposal\n590 t','Remove\n50 t BF','Phase out\ndeduction','2034 upstream\n540 t','2026 circular\ncomparison'],fontsize=9.5)
ax.set_ylabel('€ per vehicle')
fig.text(.055,.137,'The removal step restores the 540 t upstream scope. Rounded labels can differ from totals by ±€0.01.',color=muted,fontsize=10)
finish(fig,'02_cbam_waterfall','[DISCLOSED] ETS Directive Art. 10a and EU 2025/2620.  [SYNTHETIC] Frozen benchmark proxy. Q4 release due 4 Jan 2027.')

fig=canvas(3,'Inventory and substitution reduce disruption losses','Change in annual EBITDA   •   250 operating days   •   100% of uncovered orders lost in the upper bound')
ax=fig.add_axes([.10,.202,.825,.52]);tidy(ax)
for k,style in [('Upstream with inventory sales','upstream'),('Production and distribution disrupted','dual disruption')]:
    v=num(k);ax.axhline(v,color=muted,ls=(0,(4,4)),lw=1)
    ax.text(1,v+1.3,f'Lund 100-day {style}   {v:g}%',color=muted,fontsize=9)
for m,col,label in [(False,red,'Unmitigated upper bound'),(True,teal,'Extra buffer, substitution and recovery')]:
    xx=np.arange(101)
    ax.plot(xx,[loss(t,m)[-1] for t in xx],lw=3,color=col,label=label)
    for t in shock:
        v=loss(t,m)[-1];ax.scatter(t,v,color=col,zorder=3)
        ax.annotate(f'{v:.1f}%',(t,v),xytext=(0,9 if m else -16),textcoords='offset points',ha='center',color=col,weight='bold')
ax.set_ylim(-68,4);ax.set_xlim(0,105);ax.set_xticks([0,10,25,50,75,100]);ax.set_xlabel('Disruption duration in operating days',labelpad=9)
ax.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:f'{x:g}%'))
ax.legend(frameon=False,ncol=2,loc='lower left',bbox_to_anchor=(0,1.005))
finish(fig,'03_disruption_ebitda','[LITERATURE] Lund et al. (2020), THI S01 p. 52.  [SYNTHETIC] Reference lines apply at day 100 only. Mitigation costs are excluded.')
fig=canvas(4,'Rail leads on both measures at a 20 t payload',f'Rail and road use {load:g} t full loads. Air uses a {actual:g} kg parcel billed at {chargeable:g} kg volumetric weight ({chargeable/actual:.2f}×).')
ax=fig.add_axes([.112,.215,.80,.52]);ax.set_xscale('log');ax.set_yscale('log');tidy(ax,'both')

for i,k in enumerate(modes):
    col=teal if pareto(i) else blue
    if i:
        ax.annotate('',(effective[i],carbon[i]),(flat[i],carbon[i]),arrowprops=dict(arrowstyle='->',color=muted,lw=1.5))
        ax.scatter(flat[i],carbon[i],s=75,facecolors='white',edgecolors=muted,lw=1.5,zorder=2)
    ax.scatter(effective[i],carbon[i],s=100,color=col,zorder=4)
    ax.annotate(f'{k}   €{effective[i]:.3f}  /  {carbon[i]:g} g',(effective[i],carbon[i]),xytext=(5,12 if i!=1 else -22),textcoords='offset points',color=col,weight='bold')
ax.set_xlim(.018,4);ax.set_ylim(11,1200)
ax.set_xticks([.02,.03,.06,.1,.2,.5,1,2.5],['0.02','0.03','0.06','0.10','0.20','0.50','1','2.50'])
ax.set_yticks([20,30,100,300,600],['20','30','100','300','600'])
ax.minorticks_off();ax.set_xlabel('€ per physical tonne-km',labelpad=8);ax.set_ylabel('g CO₂ per tonne-km',labelpad=10)
fig.text(.112,.76,'Open circles show flat rates. Arrows show calibration. Ocean stays at €0.030/t-km without lane calibration.',color=muted,fontsize=10)
fig.text(.055,.135,'Per tonne, rail leads (€285, 220 kg CO₂). Road costs less than ocean (€570 vs €600) but emits more (1,050 vs 600 kg CO₂).',fontsize=9.6)
finish(fig,'04_freight_pareto','[DISCLOSED] THI Combined SCM pp. 146, 148, 150 and S03 p. 52.  [SYNTHETIC] Routes differ. Both axes are logarithmic.')
fig=canvas(5,'Resource management scorecard','Eight THI criteria   •   Illustrative judgments from 1 to 10   •   Higher scores indicate stronger performance')
ax=fig.add_axes([.15,.202,.49,.51],projection='polar')
ang=np.arange(8)*np.pi/4
ax.set_theta_offset(np.pi/2);ax.set_theta_direction(-1)
ax.set_xticks(ang,['Availability','Security','Efficiency and\nproductivity','Risk and\nresilience','Environmental integrity','Social and ethical\nresponsibility','Economic\nviability','Governance\nquality'])
ax.tick_params(axis='x',pad=19);ax.set_ylim(0,10);ax.set_yticks([2,4,6,8,10]);ax.set_rlabel_position(22.5)
ax.tick_params(axis='y',labelsize=8);ax.grid(color=grid);ax.spines['polar'].set_color(grid)
for vals,col,style in [(target,teal,'-'),(current,blue,'--')]:
    ax.plot(np.r_[ang,ang[0]],np.r_[vals,vals[0]],ls=style,lw=2.3,color=col,marker='o',ms=4)
    ax.fill(ang,vals,color=col,alpha=.09)
for j,(col,k,desc) in enumerate([(blue,'Current','Optimized and transparent'),(teal,'2030 target','Circular and resilient')]):
    y0=.62-.21*j
    fig.text(.70,y0,k,weight='bold',fontsize=14,color=col)
    fig.text(.70,y0-.052,f'Maturity degree {mat[j]:g} / 5',weight='bold',fontsize=12)
    fig.text(.70,y0-.095,desc,fontsize=10,color=muted)
finish(fig,'05_nrm_spider','[DISCLOSED] THI 04 p. 19 and S05 p. 22.  [SYNTHETIC] Independent scenario judgments. No BMW audit or company target is implied.')
for f in C.glob('*.png'):
    with Image.open(f) as im:
        assert im.size==(2640,1540)
        im.verify()
assert len(list(C.glob('*.png')))==5
for path in D.glob('*.csv'):
    with path.open(encoding='utf-8',newline='') as h:
        for record in csv.reader(h):
            assert all(v.strip().lower() not in ('','nan','null','none','inf','-inf') for v in record),path
print('Validated',len(written),'calculation CSVs and five PNGs. Baseline SHA-256',hashlib.sha256(lock.read_bytes()).hexdigest())

