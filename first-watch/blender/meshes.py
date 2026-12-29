"""Export the delivery scene's first frame as local mesh data for the offline inspection tool."""

import sys
from pathlib import Path
import json
import zlib
import base64
import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
ASSETS = ROOT / "out" / "views"
TITLES = {"aren": "The Colossus", "courier": "Cliffside Courier", "sloop": "Northbound Sloop", "harbor": "Strait & Harbor"}


def linear(code):
    return (np.asarray(list(bytes.fromhex(code))) / 255.0) ** 2.2


def swatch(m):
    # The web viewer uses per-corner base colours, never sampled photographs or a view projection.
    swatches = {
        "Marble": "dec7af",
        "Marble  /  polished": "f1d9bc",
        "Pale vein": "ddbf9a",
        "Marble  /  shade": "c4a58c",
        "Alabaster": "efcd91",
        "Royal wool": "c21127",
        "Red": "c62723",
        "Canvas": "fde4b9",
        "Pennon": "b30e21",
        "Scarlet": "b51c22",
        "Blued steel": "314361",
        "Shade": "192333",
        "Pine oil": "a55433",
        "Tufa 0": "ba8763",
        "Tufa 1": "bb7e65",
        "Tufa 2": "c68765",
        "Tufa 3": "ca9064",
        "Tufa 4": "be8869",
        "Tufa 5": "b87a58",
    }
    diffuse = np.asarray(m.diffuse_color)[:3]
    if m.name in swatches:
        diffuse = linear(swatches[m.name])
    return (*np.power(np.clip(diffuse, 0, 1), 1 / 2.2), m.metallic, m.roughness)


def read_array(items, key, shape, dtype):
    a = np.empty(len(items) * shape, dtype)
    items.foreach_get(key, a)
    return a.reshape(-1, shape)


def extract(obj, dg, simplify):
    source = obj if simplify and obj.modifiers.get("Light catching edges") else obj.evaluated_get(dg)
    m = source.data
    if not len(m.polygons):
        return None
    mat = np.asarray(obj.matrix_world, dtype=np.float64)
    p = read_array(m.vertices, "co", 3, np.float32) @ mat[:3, :3].T + mat[:3, 3]
    normal = read_array(m.corner_normals, "vector", 3, np.float32) @ np.linalg.inv(mat[:3, :3])
    normal /= np.maximum(1.0e-9, np.linalg.norm(normal, axis=1)[:, None])
    vert = read_array(m.loops, "vertex_index", 1, np.int32).ravel()
    palette = np.array([swatch(slot) for slot in m.materials])
    indices = read_array(m.loop_triangles, "loops", 3, np.int32)
    slots = read_array(m.loop_triangles, "material_index", 1, np.int32).ravel()
    material = np.zeros(len(m.loops), np.uint16)
    material[indices.ravel()] = np.repeat(slots, 3)
    appearance = np.rint(palette[material] * 255).astype(np.uint8)
    normals = np.rint(normal * 127).astype(np.int8).view(np.uint8)
    return p[vert].astype(np.float32), np.column_stack((normals, appearance)), indices


def select(block, obj):
    if obj.type != "MESH" or obj.hide_render:
        return False
    group = obj.users_collection[0].name[:2]
    if block == "aren":
        return group == "05" and obj.parent is not None
    if block == "courier":
        return group == "07"
    if block == "sloop":
        return group == "06"
    if group == "02":
        return obj.name.startswith(("White cape", "Ancient quarry", "Coral limestone"))
    if group == "09":
        pos = obj.matrix_world.translation
        return (
            110 < pos.y < 249
            and -175 < pos.x < 147
            and (obj.name.startswith(("Pine", "Spire")) or obj.scale.z > 1.92)
        )
    return group in ("03", "04", "05", "06")


def encode(meshes, block):
    lo = np.min([p.min(axis=0) for p, _, _ in meshes], axis=0)
    hi = np.max([p.max(axis=0) for p, _, _ in meshes], axis=0)
    if block == "harbor":
        lo[2] = 0.0
    origin = (lo + hi) * 0.5
    factor = 2.0 / max(hi - lo)
    vertices = []
    triangles = []
    count = 0
    for p, attrs, tri in meshes:
        # Interleave signed positions, signed normals, RGB, metallic, and roughness.
        xy = np.rint(np.clip((p - origin) * factor, -1, 1) * 32767.0).astype("<i2")
        data = np.zeros((len(p), 16), np.uint8)
        data[:, :6] = np.ascontiguousarray(xy).view(np.uint8)
        data[:, 6:14] = attrs
        records = data.view("V16").ravel()
        unique, idx = np.unique(records, return_inverse=True)
        vertices.append(unique.view(np.uint8).reshape(-1, 16))
        triangles.append(idx.ravel()[tri] + count)
        count += len(unique)
    pts = np.concatenate(vertices)
    fs = np.concatenate(triangles)
    xyz = pts[:, :6].copy().view("<i2").astype(float) / 32767.0
    # Stride planes and delta indexes compress repeated geometry without a third-party loader.
    delta = np.diff(fs.astype(np.int32).ravel(), prepend=np.int32(0)).astype("<i4")
    raw = pts.T.copy().tobytes() + delta.view(np.uint8).reshape(-1, 4).T.copy().tobytes()
    compressed = zlib.compress(raw, 6)
    meta = {
        "key": block,
        "title": TITLES[block],
        "vertices": len(pts),
        "indices": fs.size,
        "radius": float(np.sqrt((xyz**2).sum(axis=1)).max()),
        "rim": float(np.hypot(xyz[:, 0], xyz[:, 1]).max()),
        "height": float((hi[2] - lo[2]) * factor * 0.5),
        "floor": float((lo[2] - origin[2]) * factor),
        "dimensions": (hi - lo).tolist(),
    }
    print(
        block,
        meta["vertices"],
        meta["indices"] // 3,
        "triangles",
        len(compressed),
        "bytes",
        [round(q, 3) for q in meta["dimensions"]],
        flush=True,
    )
    payload = base64.b64encode(compressed).decode("ascii")
    js = (
        "window.firstWatchMesh("
        + json.dumps(meta, ensure_ascii=False, separators=(",", ":"))
        + ',\n"'
        + payload
        + '");\n'
    )
    (ASSETS / (block + ".js")).write_text(js, encoding="utf-8")


def main():
    if not bpy.app.background or not bpy.data.filepath or "First Watch" not in bpy.context.scene.name:
        raise RuntimeError("Load the final project in a separate background process.")
    scene = bpy.context.scene
    scene.frame_set(1)
    dg = bpy.context.evaluated_depsgraph_get()
    ASSETS.mkdir(parents=True, exist_ok=True)
    for key in TITLES:
        objects = [ob for ob in scene.objects if select(key, ob)]
        meshes = [extract(ob, dg, key == "harbor") for ob in objects]
        encode([mesh for mesh in meshes if mesh is not None], key)
        del meshes


if __name__ == "__main__":
    main()
