# Notes: Castells — Flow sub-class and cross-era territory

Source: `/Users/aneeshsathe/Code/prime-radiant/research/06-network-information/castells-network-society/findings.md`
Word budget: 400 words

## Does Castells' Flow extend into cross-era territory?

Castells' Flow sub-class is designed for DM-era informational paths (`path_type=technological`). It has 10 fields including `programmer_machine_id` (Layer-3 programmer designs the flow).

**Cross-era extension**: Cross-era couplings are NOT regular Flows because:
1. They span machines with different `parent_machine` values
2. Their `programmer_machine_id` may be null (no single designer) or MM-era (state)
3. They carry era-transition history in their `temporal_window` field

**However**, Castells provides the vocabulary for the INFORMATIONAL layer of cross-era couplings:
- `substrate_provision` couplings from MM to DM/LM: the MM-era electronic infrastructure (Layer 1 in Castells) that DM machines run on = `path_type: technological` with `flow_type: information`
- `zombie_dependency` couplings: DM machines depend on the MM-era node/hub structure (Layer 2 in Castells) — the command functions of global cities (Sassen) which are still organized by MM-era logic
- `parasitic_extraction` couplings: DM programmer elites (`programmer_machine_id`) route flows through MM-era infrastructure but toward DM-era OPPs

## Real virtuality saturation as cross-era coupling detector

`RVSI > 0.40` = DM Day fire condition. But RVSI crossing threshold also signals:
- MM machines that can't adapt to real virtuality → `hostile_inheritance` coupling toward LM
- MM machines that carry semiotic load in real-virtual space → `adapted_inheritance` (legal code, brand IP, patent systems)
- MM machines that become the hidden infrastructure of digital flows → `substrate_provision`

## LM informational signature [EXTRAP]

Castells predicts the LM informational regime = "real autonomy":
- `programmer_machine_id = null` (flows are self-organized, not designed by elites)
- `capture_resistance_index` rising above 0.25 is the signal
- LM flows resist capture by symbol systems

**Cross-era implication**: LM machines that have `programmer_machine_id = null` will couple BACK to DM machines where `programmer_machine_id ≠ null`. This coupling is:
- LM gets freedom from MM/DM programming constraints (benefits from substrate)
- DM's programmer elites lose control over flows that route through LM machines
- Potential `parasitic_extraction` in reverse: LM machine uses DM infrastructure but undermines DM control logic

## Space of flows vs. space of places and cross-era couplings

Castells' asymmetry:
- Flows logic = DM Day organizational form
- Places logic = MM residue (legibility, physical location, territorial administration)

Cross-era coupling between flows and places:
- DM flow infrastructure REQUIRES MM places (data centers need land, power grids, legal jurisdiction)
- This is `substrate_provision`: MM-era `corporeal` machines (physical infrastructure) provide substrate for DM-era `technological` flows
- The MM places don't know they're providing substrate; no agent has designed this dependency
