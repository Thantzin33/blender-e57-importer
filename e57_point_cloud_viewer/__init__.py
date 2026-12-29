import bpy
import numpy as np
from bpy.props import StringProperty, IntProperty, FloatProperty, BoolProperty
from bpy_extras.io_utils import ImportHelper


def _ensure_pointcloud_material(name="E57_PointCloud_Mat"):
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
    attr.attribute_name = "color"

    links.new(attr.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _write_point_attributes(pc_data, coords_centered, radius, rgba):
    count = len(coords_centered)

    if hasattr(pc_data, "points") and len(pc_data.points) == count:
        pc_data.points.foreach_set("position", coords_centered.ravel())
        pc_data.points.foreach_set("radius", np.full(count, radius, dtype=np.float32))

    pos_attr = pc_data.attributes.get("position")
    if pos_attr is not None and len(pos_attr.data) == count:
        pos_attr.data.foreach_set("vector", coords_centered.ravel())

    rad_attr = pc_data.attributes.get("radius")
    if rad_attr is not None and len(rad_attr.data) == count:
        rad_attr.data.foreach_set("value", np.full(count, radius, dtype=np.float32))

    if rgba is not None:
        col_attr = pc_data.attributes.get("color") or pc_data.attributes.new(
            name="color", type='FLOAT_COLOR', domain='POINT'
        )
        if len(col_attr.data) == count:
            col_attr.data.foreach_set("color", rgba.ravel())


class IMPORT_OT_e57_cloud_v5(bpy.types.Operator, ImportHelper):
    bl_idname = "import_scene.e57_cloud_v5"
    bl_label = "Import E57 Point Cloud (5.x)"
    bl_options = {'REGISTER', 'UNDO'}

    filename_ext = ".e57"
    filter_glob: StringProperty(default="*.e57", options={'HIDDEN'})
    step: IntProperty(name="Point Step", default=10, min=1, description="Keep every Nth point")
    point_radius: FloatProperty(name="Point Radius", default=0.02, min=0.0001)
    use_mesh_fallback: BoolProperty(
        name="Fallback to Mesh if Empty",
        default=True,
        description="Create vertex mesh if PointCloud allocation is unsupported by build",
    )

    def execute(self, context):
        try:
            import pye57
        except ImportError:
            self.report({'ERROR'}, "pye57 is not installed in Blender's Python.")
            return {'CANCELLED'}

        mat = _ensure_pointcloud_material()
        e57 = pye57.E57(self.filepath)

        for i in range(e57.scan_count):
            data = e57.read_scan(i, colors=True, ignore_missing_fields=True)
            x = data["cartesianX"][::self.step]
            y = data["cartesianY"][::self.step]
            z = data["cartesianZ"][::self.step]
            coords = np.column_stack((x, y, z)).astype(np.float32)

            origin = coords.mean(axis=0)
            coords_centered = coords - origin

            rgba = None
            if all(k in data for k in ("colorRed", "colorGreen", "colorBlue")):
                r = data["colorRed"][::self.step] / 255.0
                g = data["colorGreen"][::self.step] / 255.0
                b = data["colorBlue"][::self.step] / 255.0
                rgba = np.column_stack((r, g, b, np.ones_like(r))).astype(np.float32)

            name = f"E57_Scan_{i}"
            pc_data = bpy.data.pointclouds.new(name)
            obj = bpy.data.objects.new(name, pc_data)
            obj.location = origin.tolist()
            context.collection.objects.link(obj)

            _write_point_attributes(pc_data, coords_centered, self.point_radius, rgba)

            has_points = hasattr(pc_data, "points") and len(pc_data.points) == len(coords_centered)
            if not has_points and self.use_mesh_fallback:
                bpy.data.objects.remove(obj, do_unlink=True)
                bpy.data.pointclouds.remove(pc_data)

                mesh = bpy.data.meshes.new(name)
                mesh.from_pydata(coords_centered.tolist(), [], [])
                mesh.update()
                if rgba is not None:
                    col_attr = mesh.attributes.new(name="color", type='FLOAT_COLOR', domain='POINT')
                    col_attr.data.foreach_set("color", rgba.ravel())

                obj = bpy.data.objects.new(name, mesh)
                obj.location = origin.tolist()
                context.collection.objects.link(obj)
                self.report({'WARNING'}, f"{name}: fell back to Mesh vertices.")

            if len(obj.data.materials) == 0:
                obj.data.materials.append(mat)
            else:
                obj.data.materials[0] = mat

        return {'FINISHED'}


def menu_func_import(self, context):
    self.layout.operator(IMPORT_OT_e57_cloud_v5.bl_idname, text="E57 Point Cloud (.e57)")


def register():
    bpy.utils.register_class(IMPORT_OT_e57_cloud_v5)
    bpy.types.TOPBAR_MT_file_import.append(menu_func_import)


def unregister():
    bpy.types.TOPBAR_MT_file_import.remove(menu_func_import)
    bpy.utils.unregister_class(IMPORT_OT_e57_cloud_v5)
