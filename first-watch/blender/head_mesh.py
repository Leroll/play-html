"""Extract the CC0 Head - Planar geometry by Paul Kotelevets from the official Blender bundle."""

from pathlib import Path
from zipfile import ZipFile
import tempfile
import shutil
import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = "human-base-meshes-bundle-v1.4.1"
URL = "https://download.blender.org/demo/asset-bundles/human-base-meshes/" + BUNDLE + ".zip"
OUTPUT = ROOT / "raw" / "planar.npz"


def main():
    if not bpy.app.background:
        raise RuntimeError("Use blender -b --factory-startup --disable-autoexec.")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    path = ROOT / "drafts" / "base.zip"
    if not path.exists():
        raise FileNotFoundError(f"Save {URL} to {path}")
    with tempfile.TemporaryDirectory() as tmpdir:
        blend = Path(tmpdir) / "head.blend"
        with (
            ZipFile(path) as zf,
            zf.open(BUNDLE + "/human_base_meshes_bundle.blend") as src,
            blend.open("wb") as dst,
        ):
            shutil.copyfileobj(src, dst)
        with bpy.data.libraries.load(str(blend), link=False) as (_, data):
            data.objects = ["Head - Planar"]
        head = data.objects[0]
        if head.asset_data.license != "CC0" or head.asset_data.author != "Paul Kotelevets":
            raise RuntimeError("Unexpected asset metadata.")
        bpy.context.scene.collection.objects.link(head)
        head.modifiers[0].levels = 4
        dg = bpy.context.evaluated_depsgraph_get()
        dg.update()
        mesh = head.evaluated_get(dg).data
        if not all(len(o.vertices) == 4 for o in mesh.polygons):
            raise ValueError("Expected quads")
        p = np.zeros(len(mesh.vertices) * 3, dtype=np.float32)
        f = np.zeros(len(mesh.loops), dtype=np.int32)
        mesh.vertices.foreach_get("co", p)
        mesh.loops.foreach_get("vertex_index", f)
        OUTPUT.parent.mkdir(exist_ok=True, parents=True)
        np.savez_compressed(
            OUTPUT,
            p=p.reshape(-1, 3),
            f=f.reshape(-1, 4),
            source=URL,
            credit="CC0 • Head - Planar • Paul Kotelevets",
        )
        print("Saved", OUTPUT, len(p) // 3, len(f) // 4)


if __name__ == "__main__":
    main()
