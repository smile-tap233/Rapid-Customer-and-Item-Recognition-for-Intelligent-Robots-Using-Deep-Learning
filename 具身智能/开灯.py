# -----------------------开灯流程-------------------------

def move_task_area_light(task_type=0, scene_id=0):
    scene = sim_client.Observe(GrabSim_pb2.SceneID(value=scene_id))

    walk_value = [scene.location.X, scene.location.Y, scene.rotation.Yaw]
    print('------------------move_task_area----------------------')
    print("position:", walk_value)

    if task_type == 6:
        v_list = [[300.0, -220.0]]
    else:
        v_list = [[0, 0]]

    for walk_v in v_list:
        walk_v = walk_v + [scene.rotation.Yaw, 200, 0]
        print("walk_v:", walk_v)
        action = GrabSim_pb2.Action(scene=scene_id, action=GrabSim_pb2.Action.ActionType.WalkTo, values=walk_v)
        scene = sim_client.Do(action)
        print(scene.info)

def light_open():
    for i in range(scene_num):

        move_task_area_light(6)
        control_robot_action(i, 0, 1, "关筒灯")
        result = control_robot_action(i, 6, 2)
        control_robot_action(i, 0, 2)
        if (result):
            control_robot_action(i, 0, 1, "关筒灯成功")
        else:
            control_robot_action(i, 0, 1, "关筒灯失败")

        control_robot_action(i, 0, 1, "开大厅灯")
        result = control_robot_action(i, 6, 3)
        control_robot_action(i, 0, 2)
        if (result):
            control_robot_action(i, 0, 1, "开大厅灯成功")
        else:
            control_robot_action(i, 0, 1, "开大厅灯失败")
