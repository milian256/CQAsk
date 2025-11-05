try:
    from ocp_tessellate.convert import to_ocpgroup
except ImportError:
    from ocp_tessellate.convert import to_assembly as to_ocpgroup

try:
    # older/newer versions might export different names
    from ocp_tessellate import PartGroup
except Exception:
    from ocp_tessellate import OCP_PartGroup as PartGroup

from ocp_tessellate.convert import tessellate_group

def tessellate(
    *cad_objs, names=None, colors=None, alphas=None, progress=None, **kwargs
):
    result = to_ocpgroup(
        *cad_objs,
        names=names,
        colors=colors,
        alphas=alphas,
        progress=progress,
    )

    # Handle both tuple and object returns from to_ocpgroup
    if isinstance(result, tuple):
        part_group, instances = result
    else:
        part_group = result
        instances = None
    
    if hasattr(part_group, 'objects') and len(part_group.objects) == 1 and isinstance(
        part_group.objects[0], PartGroup
    ):
        part_group = part_group.objects[0]

    # tessellate_group signature: (group, instances, kwargs=None, progress=None, timeit=False)
    # returns: (instances_list, shapes_dict, states_dict, mapping_dict) or sometimes just 3 values
    if instances is not None:
        result = tessellate_group(part_group, instances)
    else:
        # If instances is None, we still need to pass an empty list
        result = tessellate_group(part_group, [])
    
    # Handle both 3 and 4 return values
    if len(result) == 4:
        instances_list, shapes, states, mapping = result
    elif len(result) == 3:
        instances_list, shapes, states = result
    else:
        raise ValueError(f"Unexpected number of return values from tessellate_group: {len(result)}")

    return shapes, states
