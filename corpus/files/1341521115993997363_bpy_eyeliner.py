import bpy

def extrude_vertices(sequence, mesh_name, collection):
    mesh = bpy.data.meshes.new(mesh_name)
    obj = bpy.data.objects.new(mesh_name, mesh)
    collection.objects.link(obj)
    
    verts = [(0, 0, 0)]
    edges = []
    
    directions = {
        '0': (0, 0, 1),  # ( o )
        '1': (0, 1, 0),  # ( ^ )
        '2': (1, 0, 0),  # (  >)
        '3': (0, -1, 0), # ( v )
        '4': (-1, 0, 0)  # (<  )
    }
    
    current_pos = [0, 0, 0]
    index = 0
    for digit in sequence:
        if digit in directions:
            move = directions[digit]
            current_pos = [current_pos[j] + move[j] for j in range(3)]
            verts.append(tuple(current_pos))
            edges.append((index, index + 1))
            index += 1
    
    if len(verts) > 1:
        mesh.from_pydata(verts, edges, [])
        mesh.update()

messages = {
    "message_0_east_1" : (
    "2010132233040411302321143130330040240005"
    "0320412200014222421222201100032013411135"
    "3102210440002001040401441420330220342415"
    "2313131300311321201422313314413414412115"
    "0140032121141300411101002412410040310015"
    "0403314323411221010100401204124424424025"
    "133312203301031131112112103223145"
    "13104242241303041102031232043135"
    )
}

for msg_name, msg_data in messages.items():
    collection = bpy.data.collections.new(msg_name)
    bpy.context.scene.collection.children.link(collection)
    
    sequences = msg_data.split('5')
    for i, seq in enumerate(sequences):
        if seq:
            extrude_vertices(seq, f"{msg_name}_{i}", collection)