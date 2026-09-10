import json
s = json.load(open('data/02_intermediate/state_variable_audit/summary.json'))
for n, v in s.items():
    print(f"{n}: n_sv={v['count_state_variable_entries']} cards={v['cards_as_state_variable']} loc={v['count_by_location']} "
          f"min={v['min']} max={v['max']} mean={v['mean']} med={v['median']}")
    print(f"   scales={v['scale_classes']} types={v['value_types']}")
    print(f"   units={v['units']}")
    print(f"   ranges={v['normalization_ranges']}")
    if v['string_values']:
        print(f"   strings={v['string_values']}")
    print(f"   low={[(e['card_id'], e['value'], e['unit'], e['range']) for e in v['extremes_low']]}")
    print(f"   high={[(e['card_id'], e['value'], e['unit'], e['range']) for e in v['extremes_high']]}")
