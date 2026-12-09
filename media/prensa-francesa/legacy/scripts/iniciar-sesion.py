import bpy

def connect():
    bpy.ops.blendermcp.start_server()
    return None

bpy.app.timers.register(connect, first_interval=3)
