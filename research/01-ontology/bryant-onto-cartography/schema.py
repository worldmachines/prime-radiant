"""
Bryant onto-cartography schema — Prime Radiant simulator substrate.
Source: Onto-Cartography (Edinburgh UP, 2014), Ch. 1, 6, 8.

Architecture decisions:
  Place  = Machine subclass (flat ontology; separate class for query ergonomics only).
  Path   = Machine subclass with source_id/target_id (hyperedge).
           Bryant p.143: "paths are themselves densities and fluid vectors produced
           by other machines" — not separate objects, but machines.
  gravitational_type = relational/cached; recomputed from network topology, not set
           independently. Stored as annotation, not a causal primitive.
  wave stubs = downstream agents (Turchin/Perez/Geels) populate; left Optional here.
"""

from __future__ import annotations
from enum import Enum
from typing import Optional, List
from pydantic import BaseModel, Field


# ── Enums ─────────────────────────────────────────────────────────────────────

class MachineType(str, Enum):
    corporeal = "corporeal"
    incorporeal = "incorporeal"   # iterable, not immaterial (Bryant p.235)


class SubstrateType(str, Enum):
    inanimate = "inanimate"
    animate = "animate"
    cognitive = "cognitive"
    social = "social"
    semiotic = "semiotic"         # incorporeal expressive machines


class PlasticityType(str, Enum):
    rigid = "rigid"               # structure fixed; operations constrained
    plastic = "plastic"           # can reorganize in response to environment


class GravitationalType(str, Enum):
    """
    Relational typology (Bryant Ch. 7). Depends on network position, not
    intrinsic property. Recomputed when topology changes.
    bright     = high-gravity hub; organizes satellite orbits
    dim        = peripheral; limited access to bright-object outputs
    dark       = unregistered; exercises no current gravity in the assemblage
    rogue      = erupts from outside; transforms relations on entry
    satellite  = captured in a bright object's orbit
    black_hole = extreme gravity; captures without exit
    """
    bright = "bright"
    dim = "dim"
    dark = "dark"
    rogue = "rogue"
    satellite = "satellite"
    black_hole = "black_hole"


class WorldMachinePhase(str, Enum):
    dawn = "dawn"     # constructing; ~400 yr build phase
    day = "day"       # operating; ~400 yr peak phase
    dusk = "dusk"     # declining; zombie persistence or intelligent ghost


class PaceLayer(str, Enum):
    """Stewart Brand layers — slow constrains fast."""
    nature = "nature"
    culture = "culture"
    governance = "governance"
    infrastructure = "infrastructure"
    commerce = "commerce"
    fashion = "fashion"


class CynefinRegime(str, Enum):
    clear = "clear"
    complicated = "complicated"
    complex = "complex"
    chaotic = "chaotic"


class WorldSystemPosition(str, Enum):
    core = "core"
    semi_periphery = "semi_periphery"
    periphery = "periphery"


class PathType(str, Enum):
    """
    Bryant p.149: paths include corporeal (roads, ocean currents),
    technological (radio waves, cables), semiotic (passports, legal categories).
    energetic added for metabolic/power-grid flows.
    """
    corporeal = "corporeal"
    technological = "technological"
    semiotic = "semiotic"
    energetic = "energetic"


class RelationType(str, Enum):
    symbiotic = "symbiotic"
    parasitic = "parasitic"
    competitive = "competitive"
    neutral = "neutral"


class FlowType(str, Enum):
    energy = "energy"
    matter = "matter"
    information = "information"
    semiotic = "semiotic"
    capital = "capital"


class MapType(str, Enum):
    """
    Bryant Ch. 8 pp.257-267 — four cartographic practices.
    topographical = snapshot of assemblage at time T (Bryant p.259)
    genetic       = genesis/history of how worlds came to be (p.263)
    vector        = trajectory of unfolding based on present gravity (p.264)
    modal         = possible futures via hypothetical interventions (p.266)
    """
    topographical = "topographical"
    genetic = "genetic"
    vector = "vector"
    modal = "modal"


# ── Sub-models ────────────────────────────────────────────────────────────────

class StateVariable(BaseModel):
    name: str
    value: float
    unit: Optional[str] = None
    wave_source: Optional[str] = None   # e.g. "wave0", "wave2_turchin"


class Throughput(BaseModel):
    name: str
    flow_type: FlowType
    quantity: Optional[float] = None
    unit: Optional[str] = None
    description: Optional[str] = None


# ── Core Ontological Classes ──────────────────────────────────────────────────

class Machine(BaseModel):
    id: str
    name: str
    description: Optional[str] = None

    # Bryant ontological typology
    machine_type: MachineType = MachineType.corporeal
    substrate: SubstrateType = SubstrateType.inanimate
    plasticity: PlasticityType = PlasticityType.rigid
    gravitational_type: GravitationalType = GravitationalType.dim
    has_interiority: bool = False       # "for-itself": machine monitors own states (→ Liveness)

    # Temporal — Bryant Ch. 6: time = rate of input reception per machine
    founded: Optional[int] = None       # year CE (negative = BCE)
    dissolved: Optional[int] = None
    temporal_rate: Optional[float] = None  # significant inputs processed per year

    # World-machine integration (Rao frame)
    world_machine_phase: Optional[WorldMachinePhase] = None
    pace_layer: Optional[PaceLayer] = None
    cynefin_regime: Optional[CynefinRegime] = None
    wallerstein_position: Optional[WorldSystemPosition] = None

    # Wave stubs — downstream agents populate
    secular_cycle_phase: Optional[str] = None  # Wave 2: Turchin integrative/disintegrative
    tep_phase: Optional[str] = None            # Wave 3: Perez installation/deployment
    geels_level: Optional[str] = None          # Wave 4: niche/regime/landscape

    # Throughputs and state
    inputs: List[Throughput] = Field(default_factory=list)
    outputs: List[Throughput] = Field(default_factory=list)
    state_variables: List[StateVariable] = Field(default_factory=list)

    # Containment pointer
    place_id: Optional[str] = None


class Place(Machine):
    """
    Bryant's chora: a machine whose internal relations are severable without
    destroying the ecology — contrast with tight machines where decoupling
    destroys the machine. Flat ontology: a Place IS a machine.
    Separate subclass for simulator query ergonomics (containment queries).
    """
    is_place: bool = True
    lat: Optional[float] = None
    lon: Optional[float] = None
    spatial_extent: Optional[str] = None           # "city" | "region" | "empire" | "continent"
    contained_machine_ids: List[str] = Field(default_factory=list)


class Path(Machine):
    """
    Bryant p.143: 'Paths are not something other than machines that flow along
    them, but rather are themselves densities and fluid vectors produced by other
    machines.' Implementation: Machine subclass with source/target = hyperedge.
    source_id / target_id reference Machine.id (Place, Machine, or Path).
    """
    is_path: bool = True
    source_id: str
    target_id: str
    path_type: PathType = PathType.corporeal
    relation_type: RelationType = RelationType.neutral
    bidirectional: bool = False
    gravitational_weight: float = Field(default=1.0, ge=0.0)   # path strength
    throughputs: List[Throughput] = Field(default_factory=list)


# ── Edit-language types (LLM proposal agent) ──────────────────────────────────

class EditOp(str, Enum):
    add_machine = "add_machine"
    delete_machine = "delete_machine"
    add_path = "add_path"
    delete_path = "delete_path"
    change_throughput = "change_throughput"
    split_machine = "split_machine"
    merge_machines = "merge_machines"
    reroute_path = "reroute_path"
    update_state_variable = "update_state_variable"


# ── Venice 1500 — Worked Example ─────────────────────────────────────────────

VENICE_1500_EXAMPLE: dict = {
    "place": Place(
        id="place:venice-lagoon-1500",
        name="Venice",
        description=(
            "Lagoon city-state at peak commercial and naval power c.1500. "
            "Adriatic hub of eastern Mediterranean trade; dominant spice re-exporter "
            "to northern Europe. Bright object in the proto-MM commercial network."
        ),
        machine_type=MachineType.corporeal,
        substrate=SubstrateType.social,
        plasticity=PlasticityType.plastic,
        gravitational_type=GravitationalType.bright,
        has_interiority=True,
        founded=421,
        temporal_rate=50.0,
        world_machine_phase=WorldMachinePhase.day,
        pace_layer=PaceLayer.governance,
        cynefin_regime=CynefinRegime.complex,
        wallerstein_position=WorldSystemPosition.core,
        secular_cycle_phase="integrative",
        tep_phase=None,
        geels_level="regime",
        lat=45.44,
        lon=12.33,
        spatial_extent="city-state",
        contained_machine_ids=[
            "machine:arsenale-1500",
            "machine:rialto-market-1500",
            "machine:doge-palace-1500",
        ],
        state_variables=[
            StateVariable(name="legibility_coverage", value=0.72,
                          unit="fraction", wave_source="wave0"),
            StateVariable(name="class_agency_ratio", value=2.1,
                          unit="ratio", wave_source="wave0"),
            StateVariable(name="wallerstein_centrality", value=0.88,
                          unit="index_0_1"),
        ],
    ),

    "machine": Machine(
        id="machine:arsenale-1500",
        name="Arsenale di Venezia",
        description=(
            "State shipyard — Europe's largest industrial complex c.1500. "
            "Peak output ~one galley per day. Rigid production process; "
            "satellite to the Venetian state (doge-palace-1500)."
        ),
        machine_type=MachineType.corporeal,
        substrate=SubstrateType.inanimate,
        plasticity=PlasticityType.rigid,
        gravitational_type=GravitationalType.satellite,
        has_interiority=False,
        founded=1104,
        temporal_rate=365.0,
        world_machine_phase=WorldMachinePhase.day,
        pace_layer=PaceLayer.infrastructure,
        cynefin_regime=CynefinRegime.complicated,
        wallerstein_position=WorldSystemPosition.core,
        secular_cycle_phase="integrative",
        geels_level="regime",
        place_id="place:venice-lagoon-1500",
        inputs=[
            Throughput(name="timber", flow_type=FlowType.matter,
                       quantity=10000.0, unit="tonnes/yr"),
            Throughput(name="skilled_labor", flow_type=FlowType.energy,
                       quantity=3000.0, unit="workers"),
            Throughput(name="iron_fittings", flow_type=FlowType.matter,
                       quantity=500.0, unit="tonnes/yr"),
        ],
        outputs=[
            Throughput(name="war_galleys", flow_type=FlowType.matter,
                       quantity=100.0, unit="ships/yr"),
            Throughput(name="naval_capacity", flow_type=FlowType.information,
                       description="Mediterranean power projection radius"),
        ],
        state_variables=[
            StateVariable(name="production_throughput", value=1.0, unit="galleys/day"),
            StateVariable(name="legibility_coverage", value=0.85,
                          unit="fraction", wave_source="wave0"),
        ],
    ),

    "path_to_constantinople": Path(
        id="path:venice-constantinople-1500",
        name="Venice–Constantinople galley route",
        description=(
            "Corporeal sea route + semiotic treaty path (Venetian trading-quarter "
            "rights granted 1082). Silver flows east; silks and spices west. "
            "Dusk-phase by 1500 — Ottoman conquest 1453 disrupts but does not sever."
        ),
        machine_type=MachineType.corporeal,
        substrate=SubstrateType.inanimate,
        plasticity=PlasticityType.plastic,
        gravitational_type=GravitationalType.bright,
        has_interiority=False,
        founded=1082,
        temporal_rate=12.0,
        world_machine_phase=WorldMachinePhase.dusk,
        pace_layer=PaceLayer.commerce,
        cynefin_regime=CynefinRegime.complicated,
        wallerstein_position=WorldSystemPosition.core,
        secular_cycle_phase="disintegrative",
        geels_level="regime",
        source_id="place:venice-lagoon-1500",
        target_id="place:constantinople-1500",
        path_type=PathType.corporeal,
        relation_type=RelationType.symbiotic,
        bidirectional=True,
        gravitational_weight=0.85,
        throughputs=[
            Throughput(name="silver_bullion", flow_type=FlowType.capital,
                       quantity=50000.0, unit="ducats/yr"),
            Throughput(name="eastern_silks", flow_type=FlowType.matter,
                       quantity=200.0, unit="tonnes/yr"),
        ],
        place_id="place:venice-lagoon-1500",
    ),

    "path_to_alexandria": Path(
        id="path:venice-alexandria-1500",
        name="Venice–Alexandria spice route",
        description=(
            "Adriatic-Levantine sea route. Venice monopoly on spice re-export to "
            "northern Europe. Parasitic relation: Venice extracts margin without "
            "producing the spices. Rigidity = Ottoman control of Levant choke point."
        ),
        machine_type=MachineType.corporeal,
        substrate=SubstrateType.inanimate,
        plasticity=PlasticityType.rigid,
        gravitational_type=GravitationalType.satellite,
        has_interiority=False,
        founded=1000,
        temporal_rate=4.0,
        world_machine_phase=WorldMachinePhase.dusk,
        pace_layer=PaceLayer.commerce,
        cynefin_regime=CynefinRegime.complicated,
        wallerstein_position=WorldSystemPosition.core,
        secular_cycle_phase="disintegrative",
        geels_level="regime",
        source_id="place:venice-lagoon-1500",
        target_id="place:alexandria-1500",
        path_type=PathType.corporeal,
        relation_type=RelationType.parasitic,
        bidirectional=False,
        gravitational_weight=0.90,
        throughputs=[
            Throughput(name="spices", flow_type=FlowType.matter,
                       quantity=500.0, unit="tonnes/yr",
                       description="pepper, cinnamon, cloves"),
            Throughput(name="silver", flow_type=FlowType.capital,
                       quantity=30000.0, unit="ducats/yr"),
        ],
        place_id="place:venice-lagoon-1500",
    ),
}


if __name__ == "__main__":
    import json

    for key, obj in VENICE_1500_EXAMPLE.items():
        print(f"\n=== {key} ===")
        print(json.dumps(obj.model_dump(mode="json"), indent=2))

    print("\n✓ Schema validation: OK")
    print(f"  Machine fields:  {len(Machine.model_fields)}")
    print(f"  Place fields:    {len(Place.model_fields)}")
    print(f"  Path fields:     {len(Path.model_fields)}")
    print(f"  StateVariable:   {len(StateVariable.model_fields)}")
    print(f"  Throughput:      {len(Throughput.model_fields)}")
