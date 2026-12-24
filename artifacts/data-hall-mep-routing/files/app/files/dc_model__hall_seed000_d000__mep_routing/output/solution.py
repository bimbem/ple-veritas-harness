"""Coordinated IFC4 BIM model builder for dc_model hall_seed000_d000.

Rebuilds the entire data hall coordination background (slabs, access floor,
6 structural columns, 128 racks across rows A-F with exact bay sequences and
facing rotations, 4 perimeter + 18 in-row CRAHs, 6 PDUs, cold-aisle
containment roofs and end doors, 63 ceiling + 16 in-aisle sprinkler heads)
and routes all three MEP services (Telecom Cable Tray CT-1, Power Busway BW-1,
Chilled-Water Pipe CHW-1) from their west-wall entries (x=0, y=9900) as
straight axis-aligned clash-free connected networks.

Usage:
    python3 output/solution.py [output_ifc_path]

Default output path: output/model.ifc (next to this script).
"""

import hashlib
import math
import os
import sys
import numpy as np
import ifcopenshell
import ifcopenshell.guid
import ifcopenshell.api.aggregate
import ifcopenshell.api.context
import ifcopenshell.api.geometry
import ifcopenshell.api.project
import ifcopenshell.api.pset
import ifcopenshell.api.root
import ifcopenshell.api.spatial
import ifcopenshell.api.unit

# ---------------------------------------------------------------------------
# Output path
# ---------------------------------------------------------------------------
_DEFAULT_OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "model.ifc")
OUT_PATH = sys.argv[1] if len(sys.argv) > 1 else _DEFAULT_OUT

# ---------------------------------------------------------------------------
# Hardcoded drawing literals reconciled across A-101, A-301, A-601, A-602,
# M-101, E-101, and F-101 (all dimensions in millimetres)
# ---------------------------------------------------------------------------
HALL_X = 27000.0
HALL_Y = 21000.0
TILE_PITCH = 600.0

# Vertical datums (A-301 & A-602)
Z_STRUCT_SLAB_TOP = -900.0
Z_STRUCT_SLAB_BOT = -1100.0
Z_ACCESS_FLOOR_TOP = 0.0
Z_ACCESS_FLOOR_BOT = -35.0
Z_UNDERFLOOR_MAX_TOP = -55.0       # -35 - 20 mm min under-panel clearance (TIA-942-B)
Z_CLEAR_HEIGHT_MIN = 2600.0        # ANSI/TIA-942 minimum clear headroom
Z_CEILING_SOFFIT = 3600.0
Z_CEILING_SLAB_TOP = 3800.0
Z_CEIL_DEFLECTOR = 3574.6          # 3600 - 25.4 mm below soffit (A-301 Detail 1)
Z_OVERHEAD_MAX_TOP = 3114.6        # 3574.6 - 460.0 mm sprinkler standoff

# Structural columns: 600 x 600 mm, z = 0..3600 (A-101, A-301, F-101 Detail 2)
COL_SIZE = 600.0
COLUMNS = [
    ("COL-A1", "A-1", 8400.0, 8400.0),
    ("COL-B1", "B-1", 16800.0, 8400.0),
    ("COL-C1", "C-1", 25200.0, 8400.0),
    ("COL-A2", "A-2", 8400.0, 16800.0),
    ("COL-B2", "B-2", 16800.0, 16800.0),
    ("COL-C2", "C-2", 25200.0, 16800.0),
]

# Cabinet row definitions (A-101 & A-601)
# Common west start = 1800 mm (tile col D); common cross-aisle east edge = 11400 mm (tile col T)
ROW_X_START = 1800.0
CROSS_AISLE_X_EAST = 11400.0
CAB_DEPTH = 1200.0
CAB_HEIGHT = 2000.0
CAB_RU = 42
CAB_KW = 8.0
CAB_KG = 1363.0

# Bay sequence tokens:
#   ("C1", n) -> n server cabinets (600 W)
#   ("N1", n) -> n distributor cabinets (800 W)
#   ("CU", 1) -> in-row CRAH unit (600 W)
#   ("SP", 1) -> empty spare bay (600 W)
#   ("OMIT", w) -> bay omitted for structural column (w mm)
#   ("CA", 0) -> cross-aisle break; jump x to CROSS_AISLE_X_EAST (11400 mm)
ROW_SPECS = [
    (
        "A", 3000.0, "SOUTH",
        [
            ("C1", 4), ("CU", 1), ("C1", 3), ("N1", 1), ("C1", 3), ("CU", 1),
            ("CA", 0),
            ("C1", 6), ("SP", 1), ("CU", 1), ("C1", 5),
        ],
    ),
    (
        "B", 6000.0, "NORTH",
        [
            ("C1", 4), ("CU", 1), ("C1", 5), ("N1", 2), ("CU", 1),
            ("CA", 0),
            ("C1", 7), ("SP", 1), ("CU", 1), ("C1", 5),
        ],
    ),
    (
        "C", 8400.0, "SOUTH",
        [
            ("C1", 3), ("CU", 1), ("C1", 6), ("OMIT", 1200), ("CU", 1),
            ("CA", 0),
            ("N1", 1), ("C1", 4), ("CU", 1), ("SP", 1), ("C1", 1), ("OMIT", 1200), ("C1", 3),
        ],
    ),
    (
        "D", 11400.0, "NORTH",
        [
            ("C1", 4), ("CU", 1), ("C1", 3), ("N1", 2), ("C1", 2), ("CU", 1),
            ("CA", 0),
            ("C1", 7), ("SP", 1), ("CU", 1), ("C1", 5),
        ],
    ),
    (
        "E", 13800.0, "SOUTH",
        [
            ("C1", 4), ("CU", 1), ("C1", 5), ("N1", 1), ("C1", 1), ("CU", 1),
            ("CA", 0),
            ("C1", 6), ("SP", 1), ("CU", 1), ("C1", 5),
        ],
    ),
    (
        "F", 16800.0, "NORTH",
        [
            ("C1", 4), ("CU", 1), ("C1", 5), ("OMIT", 1200), ("CU", 1),
            ("CA", 0),
            ("N1", 2), ("C1", 5), ("SP", 1), ("OMIT", 600), ("CU", 1), ("C1", 4),
        ],
    ),
]

# Perimeter CRAHs (A-101, A-601, M-101): 1200 W x 900 D x 2000 H, facing NORTH
PERIMETER_CRAHS = [
    ("CRAH-01", "B01", 600.0, 0.0),
    ("CRAH-02", "P01", 9000.0, 0.0),
    ("CRAH-03", "AC01", 16800.0, 0.0),
    ("CRAH-04", "AQ01", 25200.0, 0.0),
]

# PDUs (A-101, A-601, E-101): 762 W x 813 D x 1959 H, 225 kVA, front flush with row front
PDU_W = 762.0
PDU_D = 813.0
PDU_H = 1959.0
PDU_OFFSET_FROM_ROW_END = 1800.0
PDU_SPECS = [
    # (tag, row, tile, x_sw, y_sw, facing)
    ("PDU-01", "A", "AJ05", 21000.0, 2400.0, "SOUTH"),
    ("PDU-02", "B", "AK10", 21600.0, 6600.0 - PDU_D, "NORTH"),
    ("PDU-03", "C", "AJ14", 21200.0, 7800.0, "SOUTH"),
    ("PDU-04", "D", "AK19", 21600.0, 12000.0 - PDU_D, "NORTH"),
    ("PDU-05", "E", "AJ23", 21000.0, 13200.0, "SOUTH"),
    ("PDU-06", "F", "AK28", 22000.0, 17400.0 - PDU_D, "NORTH"),
]

# Cold-Aisle Containment (A-101, A-301 Detail 3, A-602)
CAC_ROOF_WIDTH = 1400.0
CAC_ROOF_THK = 55.5
CAC_ROOF_Z_BOT = 2000.0
CAC_DOOR_WIDTH = 1200.0
CAC_DOOR_THK = 60.0
CAC_DOOR_HEIGHT = 2055.5
CAC_PANELS_X = [(1800.0, 10200.0), (11400.0, 19800.0)]
CAC_AISLES = [
    ("CAC-BC", "ROWS B / C", 7200.0),
    ("CAC-DE", "ROWS D / E", 12600.0),
]

# Sprinkler heads (F-101, A-301)
SPRINKLER_DIAM = 50.0
CEIL_SPRINKLER_XS = [1500.0 + 3000.0 * i for i in range(9)]
CEIL_SPRINKLER_YS = [1500.0 + 3000.0 * j for j in range(7)]
# Relocations per F-101 Note 3 (avoiding 600x600 columns at (16800,16800) & (25200,16800))
CEIL_SPRINKLER_RELOC = {
    (16500.0, 16500.0): (16435.0, 16500.0),
    (25500.0, 16500.0): (25500.0, 16435.0),
}
IN_AISLE_SPRINKLER_XS = [
    2300.0, 4766.7, 7233.3, 9700.0,
    11900.0, 14366.7, 16833.3, 19300.0,
]
Z_IN_AISLE_DEFLECTOR = 1890.0

# Pathway section dimensions (A-602, E-101, M-101)
TRAY_W = 683.0
TRAY_H = 127.0
BUSWAY_W = 128.0
BUSWAY_H = 147.0
CHW_BARE_OD = 114.3
CHW_INSUL_THK = 25.4
CHW_INSUL_OD = 168.3               # Next ASTM C585 jacket OD coordinated for clash (M-101 Note 4)

# Coordinated service Z tiers (centrelines in mm)
Z_TRAY_C = -236.5                  # Under-floor: -300.0 .. -173.0 (138 mm below -35 panel)
Z_BUSWAY_C = 2700.0                # Overhead lower: 2626.5 .. 2773.5 (26.5 mm above 2600 min)
Z_CHW_C = 2960.0                   # Overhead upper: 2875.85 .. 3044.15 (70.45 mm below 3114.6)

# Butt-joint touch inset (<= 0.5 mm << 2.0 mm clash limit; guarantees 0.0 mm solid gap)
JOINT_INSET = 0.5


# ---------------------------------------------------------------------------
# Deterministic helpers
# ---------------------------------------------------------------------------
def make_guid(key: str) -> str:
    """Return a deterministic IFC 22-char compressed GUID from a string key."""
    digest = hashlib.md5(f"dc_model__hall_seed000_d000::{key}".encode("utf-8")).hexdigest()
    return ifcopenshell.guid.compress(digest)


def idx_to_col(idx: int) -> str:
    """Convert 0-based tile column index to Excel-style letters (0->A, 26->AA)."""
    n = idx + 1
    chars = []
    while n > 0:
        n, rem = divmod(n - 1, 26)
        chars.append(chr(ord("A") + rem))
    return "".join(reversed(chars))


def xy_to_tile(x: float, y: float) -> str:
    """Return access-floor tile address of SW corner (x, y) in mm."""
    ci = max(0, int(math.floor(x / TILE_PITCH + 1e-6)))
    ri = max(0, int(math.floor(y / TILE_PITCH + 1e-6))) + 1
    return f"{idx_to_col(ci)}{ri:02d}"


def facing_matrix(cx: float, cy: float, z0: float, facing: str) -> np.ndarray:
    """4x4 placement matrix with translation in METRES and rotation about footprint centre.

    Local +Y is the equipment front face:
      NORTH (+Y): angle = 0 rad
      SOUTH (-Y): angle = pi rad
    """
    m = np.eye(4, dtype=float)
    if facing == "SOUTH":
        m[0, 0] = -1.0
        m[1, 1] = -1.0
    elif facing == "EAST":
        m[0, 0] = 0.0
        m[0, 1] = 1.0
        m[1, 0] = -1.0
        m[1, 1] = 0.0
    elif facing == "WEST":
        m[0, 0] = 0.0
        m[0, 1] = -1.0
        m[1, 0] = 1.0
        m[1, 1] = 0.0
    m[:3, 3] = [cx / 1000.0, cy / 1000.0, z0 / 1000.0]
    return m


# ---------------------------------------------------------------------------
# IFC Geometry & Entity Builder
# ---------------------------------------------------------------------------
class HallBuilder:
    def __init__(self):
        self.model = ifcopenshell.api.project.create_file(version="IFC4")
        # Deterministic header timestamp
        self.model.header.file_name.name = "model.ifc"
        self.model.header.file_name.time_stamp = "2025-01-01T00:00:00"
        self.model.header.file_name.author = ("MEP Coordinator",)
        self.model.header.file_name.organization = ("Data Center Engineering",)

        self.project = self._create("IfcProject", "dc_model__hall_seed000_d000", key="project")
        ifcopenshell.api.unit.assign_unit(
            self.model, length={"is_metric": True, "raw": "MILLIMETRE"}
        )

        self.model_ctx = ifcopenshell.api.context.add_context(self.model, context_type="Model")
        self.body_ctx = ifcopenshell.api.context.add_context(
            self.model,
            context_type="Model",
            context_identifier="Body",
            target_view="MODEL_VIEW",
            parent=self.model_ctx,
        )

        self.site = self._create("IfcSite", "Data Center Site", key="site")
        self.building = self._create("IfcBuilding", "Data Hall Building", key="building")
        self.storey = self._create("IfcBuildingStorey", "Data Hall", key="storey")
        self.storey.Elevation = 0.0

        ifcopenshell.api.aggregate.assign_object(
            self.model, relating_object=self.project, products=[self.site]
        )
        ifcopenshell.api.aggregate.assign_object(
            self.model, relating_object=self.site, products=[self.building]
        )
        ifcopenshell.api.aggregate.assign_object(
            self.model, relating_object=self.building, products=[self.storey]
        )

        # Reusable origin & +Z extrusion direction
        self._origin3d = self.model.create_entity(
            "IfcCartesianPoint", Coordinates=(0.0, 0.0, 0.0)
        )
        self._pos3d = self.model.create_entity("IfcAxis2Placement3D", Location=self._origin3d)
        self._dir_z = self.model.create_entity("IfcDirection", DirectionRatios=(0.0, 0.0, 1.0))

        # Cached profiles (2D only — IfcRectangleProfileDef & IfcCircleProfileDef)
        self._rect_profiles = {}
        self._circ_profiles = {}

    def _create(self, ifc_class: str, name: str, key: str, predefined_type=None):
        kwargs = {"ifc_class": ifc_class, "name": name}
        if predefined_type is not None:
            kwargs["predefined_type"] = predefined_type
        ent = ifcopenshell.api.root.create_entity(self.model, **kwargs)
        ent.GlobalId = make_guid(key)
        return ent

    def _rect_profile(self, xdim: float, ydim: float):
        k = (round(xdim, 3), round(ydim, 3))
        if k not in self._rect_profiles:
            self._rect_profiles[k] = self.model.create_entity(
                "IfcRectangleProfileDef",
                ProfileType="AREA",
                XDim=float(xdim),
                YDim=float(ydim),
            )
        return self._rect_profiles[k]

    def _circ_profile(self, radius: float):
        k = round(radius, 4)
        if k not in self._circ_profiles:
            self._circ_profiles[k] = self.model.create_entity(
                "IfcCircleProfileDef",
                ProfileType="AREA",
                Radius=float(radius),
            )
        return self._circ_profiles[k]

    def _assign_extrusion(self, product, profile, depth: float, matrix: np.ndarray):
        solid = self.model.create_entity(
            "IfcExtrudedAreaSolid",
            SweptArea=profile,
            Position=self._pos3d,
            ExtrudedDirection=self._dir_z,
            Depth=float(depth),
        )
        rep = self.model.create_entity(
            "IfcShapeRepresentation",
            ContextOfItems=self.body_ctx,
            RepresentationIdentifier="Body",
            RepresentationType="SweptSolid",
            Items=[solid],
        )
        ifcopenshell.api.geometry.assign_representation(
            self.model, product=product, representation=rep
        )
        ifcopenshell.api.geometry.edit_object_placement(
            self.model, product=product, matrix=matrix, is_si=True
        )

    def add_pset(self, product, pset_name: str, props: dict, key: str):
        pset = ifcopenshell.api.pset.add_pset(self.model, product=product, name=pset_name)
        pset.GlobalId = make_guid(f"pset::{key}::{pset_name}")
        ifcopenshell.api.pset.edit_pset(self.model, pset=pset, properties=props)
        return pset

    def add_box(
        self,
        ifc_class: str,
        predefined_type: str,
        object_type: str,
        name: str,
        cx: float,
        cy: float,
        z0: float,
        dx: float,
        dy: float,
        dz: float,
        facing: str = "NORTH",
        pset_name: str = None,
        props: dict = None,
    ):
        el = self._create(ifc_class, name, key=f"{ifc_class}::{name}", predefined_type=predefined_type)
        el.ObjectType = object_type
        if hasattr(el, "Tag"):
            el.Tag = name
        ifcopenshell.api.spatial.assign_container(
            self.model, relating_structure=self.storey, products=[el]
        )
        prof = self._rect_profile(dx, dy)
        mat = facing_matrix(cx, cy, z0, facing)
        self._assign_extrusion(el, prof, dz, mat)
        if pset_name and props:
            self.add_pset(el, pset_name, props, key=name)
        return el

    def add_vertical_cylinder(
        self,
        ifc_class: str,
        predefined_type: str,
        object_type: str,
        name: str,
        cx: float,
        cy: float,
        z0: float,
        diameter: float,
        height: float,
        pset_name: str = None,
        props: dict = None,
    ):
        el = self._create(ifc_class, name, key=f"{ifc_class}::{name}", predefined_type=predefined_type)
        el.ObjectType = object_type
        if hasattr(el, "Tag"):
            el.Tag = name
        ifcopenshell.api.spatial.assign_container(
            self.model, relating_structure=self.storey, products=[el]
        )
        prof = self._circ_profile(diameter / 2.0)
        mat = np.eye(4, dtype=float)
        mat[:3, 3] = [cx / 1000.0, cy / 1000.0, z0 / 1000.0]
        self._assign_extrusion(el, prof, height, mat)
        if pset_name and props:
            self.add_pset(el, pset_name, props, key=name)
        return el

    def add_rect_segment(
        self,
        ifc_class: str,
        predefined_type: str,
        object_type: str,
        name: str,
        p0: tuple,
        p1: tuple,
        width: float,
        height: float,
        pset_name: str = None,
        props: dict = None,
    ):
        """Create an axis-aligned rectangular MEP segment from p0 to p1 (mm).

        width is horizontal transverse width; height is vertical Z height.
        """
        x0, y0, z0 = p0
        x1, y1, z1 = p1
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        length = math.sqrt(dx * dx + dy * dy + dz * dz)
        assert length > 1e-3, f"Zero-length segment {name}"

        el = self._create(ifc_class, name, key=f"{ifc_class}::{name}", predefined_type=predefined_type)
        el.ObjectType = object_type
        if hasattr(el, "Tag"):
            el.Tag = name
        ifcopenshell.api.spatial.assign_container(
            self.model, relating_structure=self.storey, products=[el]
        )

        # Build right-handed frame with local +Z along segment direction (p0 -> p1)
        # and local +X horizontal (width), local +Y vertical +Z (height) for horizontal runs.
        m = np.eye(4, dtype=float)
        if abs(dx) > 1e-6 and abs(dy) < 1e-6 and abs(dz) < 1e-6:
            sgn = 1.0 if dx > 0 else -1.0
            # local Z = (sgn, 0, 0), local X = (0, sgn, 0) [width], local Y = (0, 0, 1) [height]
            m[:3, 0] = [0.0, sgn, 0.0]
            m[:3, 1] = [0.0, 0.0, 1.0]
            m[:3, 2] = [sgn, 0.0, 0.0]
        elif abs(dy) > 1e-6 and abs(dx) < 1e-6 and abs(dz) < 1e-6:
            sgn = 1.0 if dy > 0 else -1.0
            # local Z = (0, sgn, 0), local X = (-sgn, 0, 0) [width], local Y = (0, 0, 1) [height]
            m[:3, 0] = [-sgn, 0.0, 0.0]
            m[:3, 1] = [0.0, 0.0, 1.0]
            m[:3, 2] = [0.0, sgn, 0.0]
        elif abs(dz) > 1e-6 and abs(dx) < 1e-6 and abs(dy) < 1e-6:
            sgn = 1.0 if dz > 0 else -1.0
            m[:3, 0] = [1.0, 0.0, 0.0]
            m[:3, 1] = [0.0, sgn, 0.0]
            m[:3, 2] = [0.0, 0.0, sgn]
        else:
            raise ValueError(f"Non-axis-aligned segment {name}: {p0} -> {p1}")

        assert abs(np.linalg.det(m[:3, :3]) - 1.0) < 1e-9
        m[:3, 3] = [x0 / 1000.0, y0 / 1000.0, z0 / 1000.0]
        prof = self._rect_profile(width, height)
        self._assign_extrusion(el, prof, length, m)
        if pset_name and props:
            self.add_pset(el, pset_name, props, key=name)
        return el

    def add_pipe_segment(
        self,
        name: str,
        p0: tuple,
        p1: tuple,
        outer_diam: float,
        pset_name: str = None,
        props: dict = None,
    ):
        """Create an axis-aligned circular IfcPipeSegment from p0 to p1 (mm)."""
        x0, y0, z0 = p0
        x1, y1, z1 = p1
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        length = math.sqrt(dx * dx + dy * dy + dz * dz)
        assert length > 1e-3, f"Zero-length pipe {name}"

        el = self._create(
            "IfcPipeSegment", name, key=f"IfcPipeSegment::{name}", predefined_type="RIGIDSEGMENT"
        )
        el.ObjectType = "ChilledWaterPipe"
        el.Tag = name
        ifcopenshell.api.spatial.assign_container(
            self.model, relating_structure=self.storey, products=[el]
        )

        m = np.eye(4, dtype=float)
        if abs(dx) > 1e-6 and abs(dy) < 1e-6 and abs(dz) < 1e-6:
            sgn = 1.0 if dx > 0 else -1.0
            m[:3, 0] = [0.0, sgn, 0.0]
            m[:3, 1] = [0.0, 0.0, 1.0]
            m[:3, 2] = [sgn, 0.0, 0.0]
        elif abs(dy) > 1e-6 and abs(dx) < 1e-6 and abs(dz) < 1e-6:
            sgn = 1.0 if dy > 0 else -1.0
            m[:3, 0] = [-sgn, 0.0, 0.0]
            m[:3, 1] = [0.0, 0.0, 1.0]
            m[:3, 2] = [0.0, sgn, 0.0]
        elif abs(dz) > 1e-6 and abs(dx) < 1e-6 and abs(dy) < 1e-6:
            sgn = 1.0 if dz > 0 else -1.0
            m[:3, 0] = [1.0, 0.0, 0.0]
            m[:3, 1] = [0.0, sgn, 0.0]
            m[:3, 2] = [0.0, 0.0, sgn]
        else:
            raise ValueError(f"Non-axis-aligned pipe {name}: {p0} -> {p1}")

        assert abs(np.linalg.det(m[:3, :3]) - 1.0) < 1e-9
        m[:3, 3] = [x0 / 1000.0, y0 / 1000.0, z0 / 1000.0]
        prof = self._circ_profile(outer_diam / 2.0)
        self._assign_extrusion(el, prof, length, m)
        if pset_name and props:
            self.add_pset(el, pset_name, props, key=name)
        return el


# ---------------------------------------------------------------------------
# Model Assembly
# ---------------------------------------------------------------------------
def build_hall(out_path: str):
    b = HallBuilder()

    # 1. Slabs (Structural Floor, Access Floor Panel ONLY z=-35..0, Ceiling Slab)
    b.add_box(
        "IfcSlab", "BASESLAB", "StructuralSlab", "StructuralFloorSlab",
        cx=HALL_X / 2.0, cy=HALL_Y / 2.0, z0=Z_STRUCT_SLAB_BOT,
        dx=HALL_X, dy=HALL_Y, dz=Z_STRUCT_SLAB_TOP - Z_STRUCT_SLAB_BOT,
        pset_name="Pset_DCM_Structure",
        props={
            "ElementType": "StructuralFloorSlab",
            "TopElevation_mm": Z_STRUCT_SLAB_TOP,
            "Thickness_mm": Z_STRUCT_SLAB_TOP - Z_STRUCT_SLAB_BOT,
        },
    )
    b.add_box(
        "IfcSlab", "FLOOR", "AccessFloor", "AccessFloor",
        cx=HALL_X / 2.0, cy=HALL_Y / 2.0, z0=Z_ACCESS_FLOOR_BOT,
        dx=HALL_X, dy=HALL_Y, dz=Z_ACCESS_FLOOR_TOP - Z_ACCESS_FLOOR_BOT,
        pset_name="Pset_DCM_AccessFloor",
        props={
            "PanelThickness_mm": 35.0,
            "TilePitch_mm": TILE_PITCH,
            "FinishedFloorElevation_mm": Z_ACCESS_FLOOR_TOP,
            "TopOfSlabElevation_mm": Z_STRUCT_SLAB_TOP,
            "UnderPanelClearance_mm": 20.0,
            "UsablePlenumDepth_mm": 845.0,
        },
    )
    b.add_box(
        "IfcSlab", "ROOF", "CeilingSlab", "CeilingSlab",
        cx=HALL_X / 2.0, cy=HALL_Y / 2.0, z0=Z_CEILING_SOFFIT,
        dx=HALL_X, dy=HALL_Y, dz=Z_CEILING_SLAB_TOP - Z_CEILING_SOFFIT,
        pset_name="Pset_DCM_Structure",
        props={
            "ElementType": "CeilingSlab",
            "SoffitElevation_mm": Z_CEILING_SOFFIT,
            "Thickness_mm": Z_CEILING_SLAB_TOP - Z_CEILING_SOFFIT,
        },
    )

    # 2. Structural Columns (6 columns, 600 x 600, z = 0..3600)
    for tag, grid_loc, cx, cy in COLUMNS:
        b.add_box(
            "IfcColumn", "COLUMN", "StructuralColumn", tag,
            cx=cx, cy=cy, z0=0.0,
            dx=COL_SIZE, dy=COL_SIZE, dz=Z_CEILING_SOFFIT,
            pset_name="Pset_DCM_Column",
            props={
                "GridLocation": grid_loc,
                "Width_mm": COL_SIZE,
                "Depth_mm": COL_SIZE,
                "Height_mm": Z_CEILING_SOFFIT,
            },
        )

    # 3. Server/Distributor Racks (128) & In-Row CRAHs (18) from bay sequences
    inrow_crahs = []
    for row_id, row_y, facing, seq in ROW_SPECS:
        x = ROW_X_START
        cab_idx = 0
        crah_idx = 0
        y_sw = row_y - CAB_DEPTH / 2.0
        for kind, val in seq:
            if kind == "CA":
                x = CROSS_AISLE_X_EAST
            elif kind == "SP":
                x += 600.0 * val
            elif kind == "OMIT":
                x += float(val)
            elif kind == "CU":
                for _ in range(val):
                    crah_idx += 1
                    w = 600.0
                    tag = f"CRAH-{row_id}{crah_idx:02d}"
                    cx = x + w / 2.0
                    inrow_crahs.append((tag, row_id, cx, row_y))
                    b.add_box(
                        "IfcUnitaryEquipment", "AIRHANDLER", "CRAH", tag,
                        cx=cx, cy=row_y, z0=0.0,
                        dx=w, dy=CAB_DEPTH, dz=CAB_HEIGHT,
                        facing=facing,
                        pset_name="Pset_DCM_CRAH",
                        props={
                            "MountType": "InRow",
                            "Row": row_id,
                            "Facing": facing,
                            "Width_mm": w,
                            "Depth_mm": CAB_DEPTH,
                            "Height_mm": CAB_HEIGHT,
                            "CoolingCapacity_kW": 50.0,
                            "Airflow_m3h": 9000.0,
                            "Service": "CHILLED WATER, DN50",
                            "TileAddress": xy_to_tile(x, y_sw),
                        },
                    )
                    x += w
            elif kind in ("C1", "N1"):
                w = 600.0 if kind == "C1" else 800.0
                for _ in range(val):
                    cab_idx += 1
                    tag = f"RACK-{row_id}{cab_idx:02d}"
                    cx = x + w / 2.0
                    b.add_box(
                        "IfcFurniture", "USERDEFINED", "Rack", tag,
                        cx=cx, cy=row_y, z0=0.0,
                        dx=w, dy=CAB_DEPTH, dz=CAB_HEIGHT,
                        facing=facing,
                        pset_name="Pset_DCM_Rack",
                        props={
                            "Row": row_id,
                            "CabinetType": kind,
                            "RU": CAB_RU,
                            "Facing": facing,
                            "Width_mm": w,
                            "Depth_mm": CAB_DEPTH,
                            "Height_mm": CAB_HEIGHT,
                            "PowerLoad_kW": CAB_KW,
                            "Weight_kg": CAB_KG,
                            "TileAddress": xy_to_tile(x, y_sw),
                        },
                    )
                    x += w

    # 4. Perimeter CRAHs (4 units along South wall, facing NORTH)
    for tag, tile, x_sw, y_sw in PERIMETER_CRAHS:
        w, d, h = 1200.0, 900.0, 2000.0
        b.add_box(
            "IfcUnitaryEquipment", "AIRHANDLER", "CRAH", tag,
            cx=x_sw + w / 2.0, cy=y_sw + d / 2.0, z0=0.0,
            dx=w, dy=d, dz=h,
            facing="NORTH",
            pset_name="Pset_DCM_CRAH",
            props={
                "MountType": "Perimeter",
                "Row": "Perimeter",
                "Facing": "NORTH",
                "Width_mm": w,
                "Depth_mm": d,
                "Height_mm": h,
                "CoolingCapacity_kW": 100.0,
                "Airflow_m3h": 20000.0,
                "Service": "CHILLED WATER, DN100",
                "TileAddress": tile,
            },
        )

    # 5. PDUs (6 units, front flush with row front face)
    for tag, row_id, tile, x_sw, y_sw, facing in PDU_SPECS:
        b.add_box(
            "IfcElectricDistributionBoard", "DISTRIBUTIONBOARD", "PDU", tag,
            cx=x_sw + PDU_W / 2.0, cy=y_sw + PDU_D / 2.0, z0=0.0,
            dx=PDU_W, dy=PDU_D, dz=PDU_H,
            facing=facing,
            pset_name="Pset_DCM_PDU",
            props={
                "RowServed": row_id,
                "Rating_kVA": 225.0,
                "Facing": facing,
                "Width_mm": PDU_W,
                "Depth_mm": PDU_D,
                "Height_mm": PDU_H,
                "WorkingSpaceFront_mm": 900.0,
                "DedicatedSpaceAbove_mm": 1800.0,
                "TileAddress": tile,
            },
        )

    # 6. Cold-Aisle Containment (4 roof panels + 8 end doors, zero overlap)
    for cac_tag, contains_str, cy in CAC_AISLES:
        door_idx = 0
        for p_idx, (x0, x1) in enumerate(CAC_PANELS_X):
            side = "West" if p_idx == 0 else "East"
            panel_len = x1 - x0
            b.add_box(
                "IfcBuildingElementProxy", "ELEMENT", "ContainmentRoof",
                f"{cac_tag}-Roof-{side}",
                cx=(x0 + x1) / 2.0, cy=cy, z0=CAC_ROOF_Z_BOT,
                dx=panel_len, dy=CAC_ROOF_WIDTH, dz=CAC_ROOF_THK,
                pset_name="Pset_DCM_Containment",
                props={
                    "Tag": cac_tag,
                    "Contains": contains_str,
                    "Component": "RoofPanel",
                    "Section": side,
                    "Length_mm": panel_len,
                    "Width_mm": CAC_ROOF_WIDTH,
                    "Thickness_mm": CAC_ROOF_THK,
                    "UndersideElevation_mm": CAC_ROOF_Z_BOT,
                },
            )
            # End doors placed flush outside each panel end (no overlap with roof or racks)
            for door_cx, end_lbl in [
                (x0 - CAC_DOOR_THK / 2.0, f"{side}West"),
                (x1 + CAC_DOOR_THK / 2.0, f"{side}East"),
            ]:
                door_idx += 1
                b.add_box(
                    "IfcDoor", "DOOR", "ContainmentDoor",
                    f"{cac_tag}-Door-{door_idx:02d}",
                    cx=door_cx, cy=cy, z0=0.0,
                    dx=CAC_DOOR_THK, dy=CAC_DOOR_WIDTH, dz=CAC_DOOR_HEIGHT,
                    pset_name="Pset_DCM_Containment",
                    props={
                        "Tag": cac_tag,
                        "Contains": contains_str,
                        "Component": "EndDoor",
                        "EndPosition": end_lbl,
                        "Width_mm": CAC_DOOR_WIDTH,
                        "Thickness_mm": CAC_DOOR_THK,
                        "Height_mm": CAC_DOOR_HEIGHT,
                    },
                )

    # 7. Sprinkler Heads (63 ceiling + 16 in-aisle = 79 heads)
    ceil_idx = 0
    for gy in CEIL_SPRINKLER_YS:
        for gx in CEIL_SPRINKLER_XS:
            ceil_idx += 1
            hx, hy = CEIL_SPRINKLER_RELOC.get((gx, gy), (gx, gy))
            relocated = (hx != gx) or (hy != gy)
            b.add_vertical_cylinder(
                "IfcFireSuppressionTerminal", "SPRINKLER", "CeilingSprinkler",
                f"SPR-C{ceil_idx:02d}",
                cx=hx, cy=hy, z0=Z_CEIL_DEFLECTOR,
                diameter=SPRINKLER_DIAM, height=Z_CEILING_SOFFIT - Z_CEIL_DEFLECTOR,
                pset_name="Pset_DCM_Sprinkler",
                props={
                    "MountType": "Ceiling",
                    "DeflectorElevation_mm": Z_CEIL_DEFLECTOR,
                    "KeepClearBelow_mm": 460.0,
                    "MaxCoverage_m2": 20.9,
                    "MaxSpacing_mm": 4600.0,
                    "RelocatedForStructure": relocated,
                },
            )

    aisle_idx = 0
    for cac_tag, _, cy in CAC_AISLES:
        for hx in IN_AISLE_SPRINKLER_XS:
            aisle_idx += 1
            b.add_vertical_cylinder(
                "IfcFireSuppressionTerminal", "SPRINKLER", "InAisleSprinkler",
                f"SPR-A{aisle_idx:02d}",
                cx=hx, cy=cy, z0=Z_IN_AISLE_DEFLECTOR,
                diameter=SPRINKLER_DIAM, height=CAC_ROOF_Z_BOT - Z_IN_AISLE_DEFLECTOR,
                pset_name="Pset_DCM_Sprinkler",
                props={
                    "MountType": "InAisle",
                    "ContainmentAisle": cac_tag,
                    "DeflectorElevation_mm": Z_IN_AISLE_DEFLECTOR,
                    "KeepClearBelow_mm": 460.0,
                    "MaxCoverage_m2": 20.9,
                    "MaxSpacing_mm": 4600.0,
                },
            )

    # 8. Routed MEP Services (Straight axis-aligned segments, flush butt-joints)
    # -----------------------------------------------------------------------
    # 8A. Telecom Cable Tray (CT-1): 683 x 127 mm, UNDER-FLOOR z_c = -236.5
    # -----------------------------------------------------------------------
    tray_x_trunk = 1800.0
    tray_hw = TRAY_W / 2.0
    tray_segs = [
        ("CT-01-Entry",  (0.0, 9900.0, Z_TRAY_C),
                         (tray_x_trunk - tray_hw + JOINT_INSET, 9900.0, Z_TRAY_C), "X"),
        ("CT-02-Trunk",  (tray_x_trunk, 4500.0 - tray_hw, Z_TRAY_C),
                         (tray_x_trunk, 15300.0 + tray_hw, Z_TRAY_C), "Y"),
        ("CT-03-RowAB",  (tray_x_trunk + tray_hw - JOINT_INSET, 4500.0, Z_TRAY_C),
                         (17000.0, 4500.0, Z_TRAY_C), "X"),
        ("CT-04-RowCD",  (tray_x_trunk + tray_hw - JOINT_INSET, 9900.0, Z_TRAY_C),
                         (17000.0, 9900.0, Z_TRAY_C), "X"),
        ("CT-05-RowEF",  (tray_x_trunk + tray_hw - JOINT_INSET, 15300.0, Z_TRAY_C),
                         (17400.0, 15300.0, Z_TRAY_C), "X"),
    ]
    for name, p0, p1, axis in tray_segs:
        seg_len = abs(p1[0] - p0[0]) + abs(p1[1] - p0[1]) + abs(p1[2] - p0[2])
        b.add_rect_segment(
            "IfcCableCarrierSegment", "CABLELADDERSEGMENT", "CableTray", name,
            p0=p0, p1=p1, width=TRAY_W, height=TRAY_H,
            pset_name="Pset_DCM_Pathway",
            props={
                "Tag": "CT-1",
                "Service": "TelecomCableTray",
                "Zone": "UnderFloor",
                "Axis": axis,
                "Width_mm": TRAY_W,
                "Height_mm": TRAY_H,
                "CenterElevation_mm": Z_TRAY_C,
                "BottomElevation_mm": Z_TRAY_C - TRAY_H / 2.0,
                "TopElevation_mm": Z_TRAY_C + TRAY_H / 2.0,
                "Length_mm": round(seg_len, 2),
                "MinSeparationFromPower_mm": 300.0,
            },
        )

    # -----------------------------------------------------------------------
    # 8B. Power Busway (BW-1): 128 x 147 mm, OVERHEAD lower tier z_c = 2700.0
    # -----------------------------------------------------------------------
    bw_x_trunk = 1800.0
    bw_hw = BUSWAY_W / 2.0
    bw_segs = [
        ("BW-01-Entry",  (0.0, 9900.0, Z_BUSWAY_C),
                         (bw_x_trunk - bw_hw + JOINT_INSET, 9900.0, Z_BUSWAY_C), "X"),
        ("BW-02-Trunk",  (bw_x_trunk, 4500.0 - bw_hw, Z_BUSWAY_C),
                         (bw_x_trunk, 15300.0 + bw_hw, Z_BUSWAY_C), "Y"),
        ("BW-03-RowAB",  (bw_x_trunk + bw_hw - JOINT_INSET, 4500.0, Z_BUSWAY_C),
                         (17000.0, 4500.0, Z_BUSWAY_C), "X"),
        ("BW-04-RowCD",  (bw_x_trunk + bw_hw - JOINT_INSET, 9900.0, Z_BUSWAY_C),
                         (17000.0, 9900.0, Z_BUSWAY_C), "X"),
        ("BW-05-RowEF",  (bw_x_trunk + bw_hw - JOINT_INSET, 15300.0, Z_BUSWAY_C),
                         (17400.0, 15300.0, Z_BUSWAY_C), "X"),
    ]
    for name, p0, p1, axis in bw_segs:
        seg_len = abs(p1[0] - p0[0]) + abs(p1[1] - p0[1]) + abs(p1[2] - p0[2])
        b.add_rect_segment(
            "IfcCableSegment", "BUSBARSEGMENT", "Busway", name,
            p0=p0, p1=p1, width=BUSWAY_W, height=BUSWAY_H,
            pset_name="Pset_DCM_Pathway",
            props={
                "Tag": "BW-1",
                "Service": "PowerBusway",
                "Zone": "Overhead",
                "Axis": axis,
                "Width_mm": BUSWAY_W,
                "Height_mm": BUSWAY_H,
                "CenterElevation_mm": Z_BUSWAY_C,
                "BottomElevation_mm": Z_BUSWAY_C - BUSWAY_H / 2.0,
                "TopElevation_mm": Z_BUSWAY_C + BUSWAY_H / 2.0,
                "Length_mm": round(seg_len, 2),
                "MaxSupportSpacing_mm": 1500.0,
            },
        )

    # -----------------------------------------------------------------------
    # 8C. Chilled-Water Pipe (CHW-1): DN100 bare 114.3 / insulated OD 168.3 mm,
    #     OVERHEAD upper tier z_c = 2960.0 (zero PDU overlap, 530.45 mm below
    #     ceiling sprinkler deflectors, 102.35 mm above Busway)
    # -----------------------------------------------------------------------
    chw_x_trunk = 1800.0
    chw_r = CHW_INSUL_OD / 2.0
    chw_segs = [
        ("CHW-01-Entry",     (0.0, 9900.0, Z_CHW_C),
                             (chw_x_trunk - chw_r + JOINT_INSET, 9900.0, Z_CHW_C), "X"),
        ("CHW-02-Trunk",     (chw_x_trunk, 1750.0 - chw_r, Z_CHW_C),
                             (chw_x_trunk, 15800.0 + chw_r, Z_CHW_C), "Y"),
        ("CHW-03-PerimWest", (1500.0, 1750.0, Z_CHW_C),
                             (chw_x_trunk - chw_r + JOINT_INSET, 1750.0, Z_CHW_C), "X"),
        ("CHW-04-PerimRowA", (chw_x_trunk + chw_r - JOINT_INSET, 1750.0, Z_CHW_C),
                             (25400.0, 1750.0, Z_CHW_C), "X"),
        ("CHW-05-RowBC",     (chw_x_trunk + chw_r - JOINT_INSET, 7200.0, Z_CHW_C),
                             (17000.0, 7200.0, Z_CHW_C), "X"),
        ("CHW-06-RowDE",     (chw_x_trunk + chw_r - JOINT_INSET, 12600.0, Z_CHW_C),
                             (17000.0, 12600.0, Z_CHW_C), "X"),
        ("CHW-07-RowF",      (chw_x_trunk + chw_r - JOINT_INSET, 15800.0, Z_CHW_C),
                             (17500.0, 15800.0, Z_CHW_C), "X"),
    ]
    for name, p0, p1, axis in chw_segs:
        seg_len = abs(p1[0] - p0[0]) + abs(p1[1] - p0[1]) + abs(p1[2] - p0[2])
        b.add_pipe_segment(
            name, p0=p0, p1=p1, outer_diam=CHW_INSUL_OD,
            pset_name="Pset_DCM_Pathway",
            props={
                "Tag": "CHW-1",
                "Service": "ChilledWaterPipe",
                "Zone": "Overhead",
                "Axis": axis,
                "NominalDiameter": "DN100",
                "BareOD_mm": CHW_BARE_OD,
                "InsulationThickness_mm": CHW_INSUL_THK,
                "InsulatedOD_mm": CHW_INSUL_OD,
                "CenterElevation_mm": Z_CHW_C,
                "BottomElevation_mm": round(Z_CHW_C - chw_r, 2),
                "TopElevation_mm": round(Z_CHW_C + chw_r, 2),
                "Length_mm": round(seg_len, 2),
            },
        )

    # 9. Diagnostic Supports & Hangers (optional, clash-free, respecting max spacing)
    #    - BuswayHanger: <= 1450 mm spacing (code max 1500 mm per NFPA 70 Art. 368 & A-602)
    #    - PipeHanger: <= 2400 mm spacing (ASME B31.9 DN100 steel pipe), >= 31 mm below CHW OD
    #    - TraySupport: <= 1500 mm spacing, under-floor pedestals z = -895..-305
    sup_idx = 0

    def place_supports(segs, spacing, obj_type, z0, dz, w_trans, l_along, margin_ends=350.0):
        nonlocal sup_idx
        for seg_name, p0, p1, axis in segs:
            if axis == "X":
                a, c = min(p0[0], p1[0]) + margin_ends, max(p0[0], p1[0]) - margin_ends
                if c < a:
                    pts = [((p0[0] + p1[0]) / 2.0, p0[1])]
                else:
                    n = max(1, int(math.ceil((c - a) / spacing)))
                    xs = np.linspace(a, c, n + 1)
                    pts = [(float(x), p0[1]) for x in xs]
                dx, dy = l_along, w_trans
            else:
                a, c = min(p0[1], p1[1]) + margin_ends, max(p0[1], p1[1]) - margin_ends
                if c < a:
                    pts = [(p0[0], (p0[1] + p1[1]) / 2.0)]
                else:
                    n = max(1, int(math.ceil((c - a) / spacing)))
                    ys = np.linspace(a, c, n + 1)
                    pts = [(p0[0], float(y)) for y in ys]
                dx, dy = w_trans, l_along

            for sx, sy in pts:
                sup_idx += 1
                b.add_box(
                    "IfcBuildingElementProxy", "ELEMENT", obj_type,
                    f"SUP-{obj_type}-{sup_idx:03d}",
                    cx=sx, cy=sy, z0=z0, dx=dx, dy=dy, dz=dz,
                    pset_name="Pset_DCM_Support",
                    props={
                        "SupportType": obj_type,
                        "HostSegment": seg_name,
                        "MaxSpacing_mm": float(spacing),
                        "BottomElevation_mm": z0,
                        "TopElevation_mm": z0 + dz,
                    },
                )

    # Busway brackets: z = 2602..2622 (2 mm above 2600 headroom, 4.5 mm clear below Busway 2626.5)
    place_supports(bw_segs, 1450.0, "BuswayHanger", z0=2602.0, dz=20.0, w_trans=148.0, l_along=40.0, margin_ends=300.0)
    # CHW pipe saddles: z = 2820..2844 (46.5 mm above Busway 2773.5, 31.85 mm below CHW 2875.85)
    place_supports(chw_segs, 2400.0, "PipeHanger", z0=2820.0, dz=24.0, w_trans=180.0, l_along=40.0, margin_ends=400.0)
    # Tray pedestals: z = -895..-305 (5 mm above structural slab -900, 5 mm clear below Tray -300)
    place_supports(tray_segs, 1500.0, "TraySupport", z0=-895.0, dz=590.0, w_trans=683.0, l_along=40.0, margin_ends=450.0)

    # 10. Diagnostic Service Taps / Terminations (optional, clash-free proxies)
    #     - 6 BuswayTap units (1 per row) beside BW-1 branches
    #     - 6 CableTrayDrop units (1 per row) beside CT-1 branches
    #     - 22 ChilledWaterTermination units (1 per CRAH) beside CHW-1 branches
    tap_rows = [
        ("A", 10800.0, 4500.0 - bw_hw - 70.0, 4500.0 - tray_hw - 70.0),
        ("B", 10800.0, 4500.0 + bw_hw + 70.0, 4500.0 + tray_hw + 70.0),
        ("C", 10800.0, 9900.0 - bw_hw - 70.0, 9900.0 - tray_hw - 70.0),
        ("D", 10800.0, 9900.0 + bw_hw + 70.0, 9900.0 + tray_hw + 70.0),
        ("E", 10800.0, 15300.0 - bw_hw - 70.0, 15300.0 - tray_hw - 70.0),
        ("F", 10800.0, 15300.0 + bw_hw + 70.0, 15300.0 + tray_hw + 70.0),
    ]
    for row_id, tx, bw_ty, tr_ty in tap_rows:
        b.add_box(
            "IfcBuildingElementProxy", "ELEMENT", "BuswayTap",
            f"TAP-BW-Row{row_id}",
            cx=tx, cy=bw_ty, z0=2660.0, dx=100.0, dy=100.0, dz=80.0,
            pset_name="Pset_DCM_Termination",
            props={"Service": "PowerBusway", "Target": f"Row {row_id}", "Type": "Tap"},
        )
        b.add_box(
            "IfcBuildingElementProxy", "ELEMENT", "CableTrayDrop",
            f"DROP-CT-Row{row_id}",
            cx=tx, cy=tr_ty, z0=-270.0, dx=100.0, dy=100.0, dz=60.0,
            pset_name="Pset_DCM_Termination",
            props={"Service": "TelecomCableTray", "Target": f"Row {row_id}", "Type": "Drop"},
        )

    # CHW Terminations (1 per CRAH, offset 170 mm transversely from CHW centreline so
    # >= 35 mm clear of insulated OD 168.3 and > 10 mm clear even under +25.4 mm inflation)
    chw_branch_for_row = {
        "A": (1750.0, +1.0),
        "B": (7200.0, -1.0),
        "C": (7200.0, +1.0),
        "D": (12600.0, -1.0),
        "E": (12600.0, +1.0),
        "F": (15800.0, +1.0),
    }
    for tag, row_id, cx, _ in inrow_crahs:
        by, sgn = chw_branch_for_row[row_id]
        b.add_box(
            "IfcBuildingElementProxy", "ELEMENT", "ChilledWaterTermination",
            f"TERM-CHW-{tag}",
            cx=cx, cy=by + sgn * 175.0, z0=2915.0, dx=90.0, dy=90.0, dz=90.0,
            pset_name="Pset_DCM_Termination",
            props={"Service": "ChilledWaterPipe", "Target": tag, "Type": "Termination"},
        )
    for tag, _, x_sw, _ in PERIMETER_CRAHS:
        cx = max(2100.0, min(25300.0, x_sw + 600.0))
        b.add_box(
            "IfcBuildingElementProxy", "ELEMENT", "ChilledWaterTermination",
            f"TERM-CHW-{tag}",
            cx=cx, cy=1750.0 - 175.0, z0=2915.0, dx=90.0, dy=90.0, dz=90.0,
            pset_name="Pset_DCM_Termination",
            props={"Service": "ChilledWaterPipe", "Target": tag, "Type": "Termination"},
        )

    # Ensure byte-for-byte deterministic relationship GUIDs, element lists, and unit order
    for ua in b.model.by_type("IfcUnitAssignment"):
        ua.Units = tuple(sorted(ua.Units, key=lambda u: u.id()))
    for idx, rel in enumerate(sorted(b.model.by_type("IfcRelationship"), key=lambda r: r.id())):
        rel.GlobalId = make_guid(f"rel::{rel.is_a()}::{idx}")
        if hasattr(rel, "RelatedElements") and rel.RelatedElements:
            rel.RelatedElements = tuple(sorted(rel.RelatedElements, key=lambda e: e.id()))
        if hasattr(rel, "RelatedObjects") and rel.RelatedObjects:
            rel.RelatedObjects = tuple(sorted(rel.RelatedObjects, key=lambda e: e.id()))

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    b.model.write(out_path)
    return out_path


if __name__ == "__main__":
    written = build_hall(OUT_PATH)
    print(f"Wrote IFC4 model to {written}")
