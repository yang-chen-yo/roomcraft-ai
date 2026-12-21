"""Prepare renderable meshes for the verified live point placements."""
from Integrate.grounding import file_hash, save
from Integrate.placement import write_cloud
from Integrate.portable import CASE


def reconstruct(source, target, canonical, cutaway_z=None):
    import open3d as o3d
    from Integrate.build_meshes import source_mesh
    if canonical:
        mesh, _ = source_mesh(source, canonical=True)
    else:
        mesh, _ = source_mesh(source, canonical=False, cutaway_z=cutaway_z)
    if not len(mesh.triangles) or not o3d.io.write_triangle_mesh(str(target), mesh):
        raise RuntimeError(f'Could not build an RGB render mesh from {source}')


def build_manifest(case, cache, scene, session):
    dest = case / '04_blender'
    dest.mkdir()
    room = cache / '01_spatiallm/room_original.ply'
    reference = CASE / 'points/room_filled.ply'
    # The example room and its meshes aren't in git: without them, every mesh is built here.
    case_mesh = CASE / 'meshes/room.ply'
    if case_mesh.is_file() and reference.is_file() and file_hash(room) == file_hash(reference):
        room_mesh = case_mesh
    else:
        room_mesh = session / 'scan_cutaway_mesh.ply'
        if not room_mesh.is_file():
            reconstruct(room, room_mesh, canonical=False, cutaway_z=scene.floor_z+1.40)

    assets = []
    for number, ((xyz, rgb), hint) in enumerate(zip(scene.inserted, scene.mesh_hints), 1):
        name = hint.get('builtin') if isinstance(hint, dict) else None
        mesh = CASE / 'meshes' / f'{name}.ply'
        if name in {'dog', 'shark', 'single_chair'} and mesh.is_file():
            assets.append({'name': f'{name}_{number}', 'mesh': str(mesh), 'pose': hint['pose']})
        else:
            points = dest / f'asset_{number}_world.ply'
            mesh = dest / f'asset_{number}_mesh.ply'
            write_cloud(points, xyz, rgb)
            reconstruct(points, mesh, canonical=True)
            assets.append({'name': f'asset_{number}', 'mesh': str(mesh)})
    manifest = dest / 'scene.json'
    scan_bottom = float(scene.points[:, 2].min()) - .008
    floor_z = max(scene.floor_z - .15, min(scene.floor_z - .015, scan_bottom))
    save(manifest, {'room_mesh': str(room_mesh), 'assets': assets,
                    'floor_z': floor_z,
                    'boundary': [list(xy) for xy in list(scene.room.exterior.coords)[:-1]]})
    return manifest
