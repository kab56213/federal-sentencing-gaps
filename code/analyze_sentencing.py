"""Where you're sentenced matters: district gaps in federal sentencing, FY2025.
Data: US Sentencing Commission, FY2025 Individual Offender Datafile (opafy25nid), selected columns.
Run from the repo root: python code/analyze_sentencing.py
"""
import json, os
import numpy as np, pandas as pd
import statsmodels.formula.api as smf

os.makedirs('results', exist_ok=True)
d = pd.read_csv('data/ussc_fy2025_selected.csv', low_memory=False)
DIST = {0:'Maine',1:'Massachusetts',2:'New Hampshire',3:'Rhode Island',4:'Puerto Rico',5:'Connecticut',6:'New York North',7:'New York East',8:'New York South',9:'New York West',10:'Vermont',11:'Delaware',12:'New Jersey',13:'Pennsylvania East',14:'Pennsylvania Middle',15:'Pennsylvania West',16:'Maryland',17:'North Carolina East',18:'North Carolina Middle',19:'North Carolina West',20:'South Carolina',22:'Virginia East',23:'Virginia West',24:'West Virginia North',25:'West Virginia South',26:'Alabama North',27:'Alabama Middle',28:'Alabama South',29:'Florida North',30:'Florida Middle',31:'Florida South',32:'Georgia North',33:'Georgia Middle',34:'Georgia South',35:'Louisiana East',36:'Louisiana West',37:'Mississippi North',38:'Mississippi South',39:'Texas North',40:'Texas East',41:'Texas South',42:'Texas West',43:'Kentucky East',44:'Kentucky West',45:'Michigan East',46:'Michigan West',47:'Ohio North',48:'Ohio South',49:'Tennessee East',50:'Tennessee Middle',51:'Tennessee West',52:'Illinois North',53:'Illinois Central',54:'Illinois South',55:'Indiana North',56:'Indiana South',57:'Wisconsin East',58:'Wisconsin West',60:'Arkansas East',61:'Arkansas West',62:'Iowa North',63:'Iowa South',64:'Minnesota',65:'Missouri East',66:'Missouri West',67:'Nebraska',68:'North Dakota',69:'South Dakota',70:'Arizona',71:'California North',72:'California East',73:'California Central',74:'California South',75:'Hawaii',76:'Idaho',77:'Montana',78:'Nevada',79:'Oregon',80:'Washington East',81:'Washington West',82:'Colorado',83:'Kansas',84:'New Mexico',85:'Oklahoma North',86:'Oklahoma East',87:'Oklahoma West',88:'Utah',89:'Wyoming',90:'District of Columbia',91:'Virgin Islands',93:'Guam',94:'Northern Mariana Islands',95:'Alaska',96:'Louisiana Middle'}
OFF = {1:'Administration of justice',2:'Antitrust',3:'Arson',4:'Assault',5:'Bribery/corruption',6:'Burglary/trespass',7:'Child pornography',8:'Commercialized vice',9:'Drug possession',10:'Drug trafficking',11:'Environmental',12:'Extortion/racketeering',13:'Firearms',14:'Food and drug',15:'Forgery/counterfeiting',16:'Fraud/theft/embezzlement',17:'Immigration',18:'Individual rights',19:'Kidnapping',20:'Manslaughter',21:'Money laundering',22:'Murder',23:'National defense',24:'Obscenity/other sex',25:'Prison offenses',26:'Robbery',27:'Sex abuse',28:'Stalking/harassing',29:'Tax',30:'Other'}
RNG = {0:'Within range',1:'Upward departure',2:'Substantial assistance (5K1.1)',3:'Early disposition / fast-track (5K3.1)',4:'Other government-sponsored departure',5:'Downward departure',6:'Above-range variance',7:'Government-sponsored variance',8:'Below-range variance'}
res = {'cases_in_file': int(len(d))}

# ---- sample: valid guideline range (not life), sentence known, offense level and criminal history known
s = d.dropna(subset=['XFOLSOR', 'XCRHISSR', 'GLMIN', 'GLMAX', 'SENSPCAP', 'OFFGUIDE', 'SENTRNGE']).copy()
s = s[(s.GLMIN < 9990) & (s.GLMAX < 9990)]
s['district'] = s.DISTRICT.map(DIST)
s = s[s.district.notna()]
s['offense'] = s.OFFGUIDE.map(OFF)
s['range_pos'] = s.SENTRNGE.map(RNG)
s['cell'] = s.XFOLSOR.astype(int).astype(str) + '_' + s.XCRHISSR.astype(int).astype(str)
s['y'] = np.log1p(s.SENSPCAP)                         # log(1 + months), probation = 0
s['trial'] = s.DISPOSIT.isin([3, 4, 5]).astype(int)
s['statmin_l'] = np.log1p(s.STATMIN.fillna(0).clip(upper=480))
s['has_min'] = (s.STATMIN.fillna(0) > 0).astype(int)
s['safety'] = (s.SAFE.fillna(0) > 0).astype(int)
for c in ['WEAPON', 'CAROFFAP', 'ACCAP', 'IS924C']: s[c] = s[c].fillna(0)
s['counts_l'] = np.log1p(s.NOCOUNTS.clip(upper=50))
s['gov_below'] = s.SENTRNGE.isin([2, 3, 4, 7]).astype(int)      # prosecutor-sponsored
s['judge_below'] = s.SENTRNGE.isin([5, 8]).astype(int)          # judge-initiated (non-government)
s['above'] = s.SENTRNGE.isin([1, 6]).astype(int)
s['within'] = (s.SENTRNGE == 0).astype(int)
res['analysis_cases'] = int(len(s)); res['districts'] = int(s.district.nunique())
res['range_position_share'] = s.range_pos.value_counts(normalize=True).round(4).to_dict()

# ---- block R2: how much each set of factors explains
legal = 'C(cell) + C(offense) + statmin_l + has_min + safety + WEAPON + CAROFFAP + ACCAP + IS924C + counts_l'
s['female'] = (s.MONSEX == 1).astype(float)
s['noncit'] = (s.NEWCIT == 1).astype(float)
s['race'] = s.NEWRACE.map({1: 'White', 2: 'Black', 3: 'Hispanic', 6: 'Other'})
s['educ'] = s.NEWEDUC.map({1: 'Less than HS', 3: 'HS', 5: 'Some college', 6: 'College'})
m_cell = smf.ols('y ~ C(cell)', s).fit()
m_legal = smf.ols(f'y ~ {legal}', s).fit()
m_legal_trial = smf.ols(f'y ~ {legal} + trial', s).fit()
m_dist = smf.ols(f'y ~ {legal} + trial + C(district)', s).fit()
res['r2'] = {'guideline cell only': round(m_cell.rsquared, 4), '+ offense type, mandatory minimums, enhancements': round(m_legal.rsquared, 4),
             '+ trial vs plea': round(m_legal_trial.rsquared, 4), '+ district': round(m_dist.rsquared, 4)}

# ---- district effects: OLS fixed effects, then empirical-Bayes shrinkage toward 0
def district_effects(df, formula):
    m = smf.ols(formula + ' + C(district, Treatment(reference="Virginia East"))', df).fit()
    rows = []
    for dist in sorted(df.district.unique()):
        k = f'C(district, Treatment(reference="Virginia East"))[T.{dist}]'
        b, se = (m.params[k], m.bse[k]) if k in m.params else (0.0, 0.0)
        rows.append((dist, b, se, int((df.district == dist).sum())))
    e = pd.DataFrame(rows, columns=['district', 'b', 'se', 'n'])
    w = e.n / e.n.sum(); e['b'] = e.b - (w * e.b).sum()          # center on case-weighted national average
    tau2 = max(((e.b ** 2) - e.se ** 2).mean(), 1e-6)            # between-district variance (method of moments)
    e['shrunk'] = e.b * tau2 / (tau2 + e.se ** 2)
    e['pct_vs_avg'] = (np.exp(e.shrunk) - 1) * 100
    return e, float(np.sqrt(tau2))
fx = f'y ~ {legal} + trial'
eff, sd_all = district_effects(s, fx)
res['district_sd_log'] = round(sd_all, 4)
res['district_p10_p90_pct'] = [round(float(eff.pct_vs_avg.quantile(.1)), 1), round(float(eff.pct_vs_avg.quantile(.9)), 1)]
res['district_p90_over_p10'] = round(float(np.exp(eff.shrunk.quantile(.9) - eff.shrunk.quantile(.1))), 3)

# ---- who drives the gap: rates of prosecutor- vs judge-initiated reductions by district, and effects excluding gov-sponsored cases
rates = s.groupby('district').agg(n=('y', 'size'), gov_below=('gov_below', 'mean'), judge_below=('judge_below', 'mean'),
                                 within=('within', 'mean'), above=('above', 'mean'),
                                 fasttrack=('SENTRNGE', lambda x: (x == 3).mean()), subst_assist=('SENTRNGE', lambda x: (x == 2).mean()),
                                 median_sentence=('SENSPCAP', 'median'))
eff = eff.merge(rates.reset_index(), on=['district', 'n'])
res['corr_effect_vs_gov_below'] = round(float(eff.shrunk.corr(eff.gov_below)), 3)
res['corr_effect_vs_judge_below'] = round(float(eff.shrunk.corr(eff.judge_below)), 3)
nog = s[s.gov_below == 0]
eff_ng, sd_ng = district_effects(nog, fx)
res['district_sd_log_excluding_gov_sponsored'] = round(sd_ng, 4)
res['district_p90_over_p10_excluding_gov_sponsored'] = round(float(np.exp(eff_ng.shrunk.quantile(.9) - eff_ng.shrunk.quantile(.1))), 3)
# variance of district effects explained by the two reduction rates
X = np.column_stack([np.ones(len(eff)), eff.gov_below, eff.judge_below]); wts = eff.n.to_numpy(float)
bb = np.linalg.lstsq(X * np.sqrt(wts)[:, None], eff.shrunk.to_numpy() * np.sqrt(wts), rcond=None)[0]
pred = X @ bb; res['r2_district_effect_on_reduction_rates'] = round(float(1 - np.average((eff.shrunk - pred) ** 2, weights=wts) / np.average((eff.shrunk - np.average(eff.shrunk, weights=wts)) ** 2, weights=wts)), 3)
res['range_rates_spread'] = {c: [round(float(rates[c].quantile(.1)), 3), round(float(rates[c].median()), 3), round(float(rates[c].quantile(.9)), 3)] for c in ['gov_below', 'judge_below', 'within', 'fasttrack', 'subst_assist']}

# ---- same-offense view: drug trafficking only (largest category besides immigration)
dr = s[s.offense == 'Drug trafficking']
eff_dr, sd_dr = district_effects(dr[dr.district.map(dr.district.value_counts()) >= 50], fx.replace(' + C(offense)', ''))
res['drug_trafficking_cases'] = int(len(dr)); res['drug_p90_over_p10'] = round(float(np.exp(eff_dr.shrunk.quantile(.9) - eff_dr.shrunk.quantile(.1))), 3)

# ---- demographic gaps after legal controls + district (and with/without reduction type)
dm = s.dropna(subset=['race', 'AGE']).copy()
m_demo = smf.ols(f'y ~ {legal} + trial + C(district) + C(race, Treatment("White")) + female + noncit + AGE', dm).fit(cov_type='cluster', cov_kwds={'groups': dm.DISTRICT})
m_demo2 = smf.ols(f'y ~ {legal} + trial + C(district) + C(race, Treatment("White")) + female + noncit + AGE + gov_below + judge_below + above', dm).fit(cov_type='cluster', cov_kwds={'groups': dm.DISTRICT})
def pct(m, k):
    b, (lo, hi) = m.params[k], m.conf_int().loc[k]
    return [round((np.exp(b) - 1) * 100, 1), round((np.exp(lo) - 1) * 100, 1), round((np.exp(hi) - 1) * 100, 1)]
keys = {'Black (vs White)': 'C(race, Treatment("White"))[T.Black]', 'Hispanic (vs White)': 'C(race, Treatment("White"))[T.Hispanic]',
        'Other race (vs White)': 'C(race, Treatment("White"))[T.Other]', 'Female (vs male)': 'female', 'Non-citizen (vs citizen)': 'noncit'}
res['demographic_gap_pct'] = {k: pct(m_demo, v) for k, v in keys.items()}
res['demographic_gap_pct_after_reduction_type'] = {k: pct(m_demo2, v) for k, v in keys.items()}
# who gets the reductions (linear probability, same controls)
for out in ['gov_below', 'judge_below']:
    mm = smf.ols(f'{out} ~ {legal} + trial + C(district) + C(race, Treatment("White")) + female + noncit + AGE', dm).fit(cov_type='cluster', cov_kwds={'groups': dm.DISTRICT})
    res[f'{out}_pp_gap'] = {k: [round(mm.params[v] * 100, 1), round(mm.conf_int().loc[v, 0] * 100, 1), round(mm.conf_int().loc[v, 1] * 100, 1)] for k, v in keys.items()}
res['trial_penalty_pct'] = pct(m_dist, 'trial')

# ---- outputs
eff.sort_values('shrunk').round(4).to_csv('results/district_effects.csv', index=False)
eff_dr.sort_values('shrunk').round(4).to_csv('results/district_effects_drug_trafficking.csv', index=False)
top = eff.sort_values('shrunk')
res['lowest_districts'] = top.head(5)[['district', 'pct_vs_avg', 'n', 'gov_below', 'fasttrack']].round(3).to_dict('records')
res['highest_districts'] = top.tail(5)[['district', 'pct_vs_avg', 'n', 'gov_below', 'fasttrack']].round(3).to_dict('records')
va = eff[eff.district.str.startswith('Virginia')][['district', 'pct_vs_avg', 'n']].round(2).to_dict('records'); res['virginia'] = va
json.dump(res, open('results/sentencing_results.json', 'w'), indent=1, default=str)
print(json.dumps(res, indent=1, default=str))