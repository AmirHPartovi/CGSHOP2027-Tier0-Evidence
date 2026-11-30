import hashlib
import io
import json
import resource
import sys
import time
from pathlib import Path

from cgshop2027_pyutils.grid import rasterize, rasterize_ring
from cgshop2027_pyutils.io import read_instance

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Codes" / "cgshop2027"))
from tools.rooted_flow import RootedFlowInstance, build_general_integer


path = Path(sys.argv[1])
raw = path.read_bytes()
official = read_instance(io.BytesIO(raw))
targets = frozenset(rasterize(official.region_to_cover).cells())
cx, cy = map(int, official.cutter_center)
offsets = frozenset(rasterize_ring(official.cutter).translated(-cx, -cy).cells())
instance = RootedFlowInstance(
    instance_identity=official.instance_uid,
    source_sha256=hashlib.sha256(raw).hexdigest(),
    robots=official.number_of_cutters,
    target_cells=targets,
    cutter_offsets=offsets,
)

started = time.perf_counter()
model = build_general_integer(instance)
build_seconds = time.perf_counter() - started
nonzeros = sum(len(row.coefficients) for row in model.constraints.values())
print(
    json.dumps(
        {
            "stage": "model_built",
            "instance_uid": instance.instance_identity,
            "source_sha256": instance.source_sha256,
            "formulation": model.formulation,
            "specification": model.specification_version,
            "model_build_seconds": build_seconds,
            "variables": len(model.variables),
            "constraints": len(model.constraints),
            "nonzeros": nonzeros,
            "variable_domains": model.variable_counts(),
            "family_counts": model.family_counts(),
            "process_peak_rss_bytes": resource.getrusage(
                resource.RUSAGE_SELF
            ).ru_maxrss,
        },
        sort_keys=True,
    ),
    flush=True,
)

fingerprint_started = time.perf_counter()
fingerprint = model.sha256()
print(
    json.dumps(
        {
            "stage": "fingerprint_computed",
            "model_fingerprint": fingerprint,
            "fingerprint_seconds": time.perf_counter() - fingerprint_started,
            "process_peak_rss_bytes": resource.getrusage(
                resource.RUSAGE_SELF
            ).ru_maxrss,
        },
        sort_keys=True,
    ),
    flush=True,
)
