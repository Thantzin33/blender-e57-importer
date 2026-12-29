bl_info = {
    "name": "E57 Point Cloud Importer (3.6)",
    "author": "Thant Zin Oo",
    "version": (0, 3, 0),
    "blender": (3, 6, 0),
    "location": "File > Import > E57 Point Cloud (.e57)",
    "description": "Import .e57 point clouds as Mesh vertices in Blender 3.6",
    "category": "Import-Export",
}

import bpy
import numpy as np
from bpy.props import StringProperty, IntProperty
from bpy_extras.io_utils import ImportHelper


def _ensure_color_material(name="E57_PointCloud_Mat", attr_name="color"):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    attr = nodes.new("ShaderNodeAttribute")
    attr.attribute_name = attr_name

    links.new(attr.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


class IMPORT_OT_e57_cloud_36(bpy.types.Operator, ImportHelper):
    bl_idname = "import_scene.e57_cloud_36"
    bl_label = "Import E57 Point Cloud (3.6)"
    bl_options = {'REGISTER', 'UNDO'}

    filename_ext = ".e57"
    filter_glob: StringProperty(default="*.e57", options={'HIDDEN'})
    step: IntProperty(name="Point Step", default=10, min=1, description="Keep every Nth point")

    def execute(self, context):
        try:
            import pye57
        except ImportError:
            self.report({'ERROR'}, "pye57 is not installed in Blender 3.6 Python.")
            return {'CANCELLED'}

        mat = _ensure_color_material()
        e57 = pye57.E57(self.filepath)

        for i in range(e57.scan_count):
            data = e57.read_scan(i, colors=True, ignore_missing_fields=True)
            x = data["cartesianX"][::self.step]
            y = data["cartesianY"][::self.step]
            z = data["cartesianZ"][::self.step]
            coords = np.column_stack((x, y, z)).astype(np.float32)

            origin = coords.mean(axis=0)
            coords_centered = coords - origin

            name = f"E57_Scan_{i}"
            mesh = bpy.data.meshes.new(name)
            mesh.from_pydata(coords_centered.tolist(), [], [])
            mesh.update()

            if all(k in data for k in ("colorRed", "colorGreen", "colorBlue")):
                r = data["colorRed"][::self.step] / 255.0
                g = data["colorGreen"][::self.step] / 255.0
                b = data["colorBlue"][::self.step] / 255.0
                rgba = np.column_stack((r, g, b, np.ones_like(r))).astype(np.float32)
                col_attr = mesh.attributes.new(name="color", type='FLOAT_COLOR', domain='POINT')
                col_attr.data.foreach_set("color", rgba.ravel())

            obj = bpy.data.objects.new(name, mesh)
            obj.location = origin.tolist()
            context.collection.objects.link(obj)
            obj.data.materials.append(mat)

        return {'FINISHED'}


def menu_func_import(self, context):
    self.layout.operator(IMPORT_OT_e57_cloud_36.bl_idname, text="E57 Point Cloud (.e57)")


def register():
    bpy.utils.register_class(IMPORT_OT_e57_cloud_36)
    bpy.types.TOPBAR_MT_file_import.append(menu_func_import)


def unregister():
    bpy.types.TOPBAR_MT_file_import.remove(menu_func_import)
    bpy.utils.unregister_class(IMPORT_OT_e57_cloud_36)