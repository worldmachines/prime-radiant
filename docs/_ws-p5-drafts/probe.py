import yaml, glob, collections
files = sorted(glob.glob('data/01_raw/cards/*.yaml'))
print('cards:', len(files))
d = yaml.safe_load(open(files[0]))
print('top keys:', list(d.keys()))
print('first sv:', d['state_variables'][0])
ps = d.get('phase_snapshots') or []
print('phase_snapshots:', len(ps))
if ps:
    print('snap keys:', list(ps[0].keys()))
    print('snap sv0:', ps[0]['state_variables'][0])
svkeys = collections.Counter(); n_snaps = 0; n_sv = 0; n_ps_sv = 0
fields = collections.Counter()
value_types = collections.Counter()
for f in files:
    d = yaml.safe_load(open(f))
    n_sv += len(d.get('state_variables') or [])
    for sv in d.get('state_variables') or []:
        fields.update(sv.keys()); value_types[type(sv.get('value')).__name__] += 1
    for s in d.get('phase_snapshots') or []:
        n_snaps += 1
        n_ps_sv += len(s.get('state_variables') or [])
        for sv in s.get('state_variables') or []:
            fields.update(sv.keys()); value_types[type(sv.get('value')).__name__] += 1
    for k in ('firing_predicate','firing_predicates','psi','opp_strength','gravitational_weight','delanda_territorialization','delanda_coding','black_box_depth','purification_index','double_click_error','proletarianization_risk','regime','machine_lifespan','local_time_rate','eci','command_function_density','headquarters_count','business_services_share','financial_services_share','network_centrality','labour_polarization_index','aps_export_orientation','expulsion_index_city'):
        if k in d and d[k] is not None: svkeys[k]+=1
print('card-level sv:', n_sv, 'snapshots:', n_snaps, 'snapshot sv:', n_ps_sv)
print('sv fields:', fields.most_common())
print('value types:', value_types.most_common())
print('top-level fields present:', svkeys.most_common())
