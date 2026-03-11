
#!/usr/bin/env python3
# -*- encoding: utf-8 -*-
# enconding = utf8
import sys
import time
import grpc

sys.path.append('./')
sys.path.append('../')

import matplotlib.pyplot as plt
import numpy as np
from mpl_toolkits.axes_grid1 import make_axes_locatable

import GrabSim_pb2_grpc
import GrabSim_pb2

channel = grpc.insecure_channel('localhost:30001', options=[
    ('grpc.max_send_message_length', 1024 * 1024 * 1024),
    ('grpc.max_receive_message_length', 1024 * 1024 * 1024)
])

sim_client = GrabSim_pb2_grpc.GrabSimStub(channel)


def Init():
    sim_client.Init(GrabSim_pb2.NUL())


def AcquireAvailableMaps():
    AvailableMaps = sim_client.AcquireAvailableMaps(GrabSim_pb2.NUL())
    print(AvailableMaps)


def SetWorld(map_id=0, scene_num=1):
    world = sim_client.SetWorld(GrabSim_pb2.BatchMap(count=scene_num, mapID=map_id))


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
        walk_v = walk_v + [scene.rotation.Yaw, 60, 0]
        print("walk_v:", walk_v)
        action = GrabSim_pb2.Action(scene=scene_id, action=GrabSim_pb2.Action.ActionType.WalkTo, values=walk_v)
        scene = sim_client.Do(action)
        print(scene.info)


def control_robot_action(scene_id=0, type=0, action=0, message="你好"):
    scene = sim_client.ControlRobot(GrabSim_pb2.ControlInfo(scene=scene_id, type=type, action=action, content=message))
    if (str(scene.info).find("Action Success") > -1):
        print(scene.info)
        return True
    else:
        print(scene.info)
        return False


if __name__ == '__main__':
    map_id = 11
    scene_num = 1

    Init()
    AcquireAvailableMaps()
    SetWorld(map_id, scene_num)
    time.sleep(5.0)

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

        move_task_area_light(6)
        control_robot_action(i, 0, 1, "关大厅灯")
        result = control_robot_action(i, 6, 4)
        control_robot_action(i, 0, 2)
        if (result):
            control_robot_action(i, 0, 1, "关大厅灯成功")
        else:
            control_robot_action(i, 0, 1, "关大厅灯失败")

        control_robot_action(i, 0, 1, "开筒灯")
        result = control_robot_action(i, 6, 1)
        control_robot_action(i, 0, 2)
        if (result):
            control_robot_action(i, 0, 1, "开筒灯成功")
        else:
            control_robot_action(i, 0, 1, "关筒灯失败")