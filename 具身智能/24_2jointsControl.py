'''

'''
'''
躯干和双臂一共21个关节可分别控制转动到指定角度	
values = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
sim_client.Do(GrabSim_pb2.Action(scene = scene_id, action = GrabSim_pb2.Action.ActionType.RotateJoints, values = values))

双手10个关节可分别控制转动到指定角度	
values= [-6, 0, 45, 45, 45, -6, 0, 45, 45, 45]
sim_client.Do(GrabSim_pb2.Action(scene = scene_id, action = GrabSim_pb2.Action.ActionType.Finger, values = values))

输入末端位置,IK控制胳膊移动到可达位置
handNum=1是左手
handNum=2是右手
HandPostureObject = [GrabSim_pb2.HandPostureInfos.HandPostureObject(handNum = 1, x = 30, y = 40, z = 80, roll = 0, pitch = 0, yaw = 0)]
sim_client.GetIKControlInfos(GrabSim_pb2.HandPostureInfos(scene = scene_id, handPostureObjects = HandPostureObject))"

'''

#!/usr/bin/env python3
# -*- encoding: utf-8 -*-
import sys
import time
import grpc

sys.path.append('venv/')
sys.path.append('/')

import matplotlib.pyplot as plt
import numpy as np
from mpl_toolkits.axes_grid1 import make_axes_locatable

import GrabSim_pb2_grpc
import GrabSim_pb2

# 设置本地端口号，每次通信能够发送数据量大小和接受的数据量大小
channel = grpc.insecure_channel('localhost:30001',options=[
            ('grpc.max_send_message_length', 1024*1024*1024),
            ('grpc.max_receive_message_length', 1024*1024*1024)
        ])

#根据上述设置channel，创建连接，python端和UE端的接口对象
sim_client = GrabSim_pb2_grpc.GrabSimStub(channel)

# 函数1(新增version2)：初始化，卸载已经加载的关卡，清除所有机器人
def Init():
    sim_client.Init(GrabSim_pb2.NUL())


# 函数2(新增version2)：获取当前可加载的地图信息(地图名字、地图尺寸)
def AcquireAvailableMaps():
    AvailableMaps = sim_client.AcquireAvailableMaps(GrabSim_pb2.NUL())
    print(AvailableMaps)


# 函数3(新增version2)：获取当前可加载的地图信息(地图名字、场景数量)
#         根据mapID加载指定地图  如果scene_num>1,则根据地图尺寸偏移后加载多个相同地图。这样就可以在一个关卡中训练多个地图
def SetWorld(map_id=0, scene_num=1):
    print('------------------SetWorld----------------------')
    world = sim_client.SetWorld(GrabSim_pb2.BatchMap(count=scene_num, mapID=map_id))


# 函数4(新增version2)：返回场景的状态信息
# 1返回机器人的位置和旋转 2返回各个关节的名字和旋转 3返回场景中标记的物品信息(名字、类型、位置、旋转)
# 4返回场景中行人的信息(名字、位置、旋转、速度) 5返回机器人手指和双臂的碰撞信息
def Observe(scene_id=0):
    print('------------------show_env_info----------------------')
    scene = sim_client.Observe(GrabSim_pb2.SceneID(value=scene_id))
    print(
        # 当前环境中，
        # 机器人所在的位置 scene.location，当前机器人朝向的角度scene.rotation
        f"location:{[scene.location]}, rotation:{scene.rotation}\n",

        # 当前场景中                 关节数量、                       手指数量
        f"joints number:{len(scene.joints)}, fingers number:{len(scene.fingers)}\n",

        # 当前场景中                     对象数量                       行人数量
        f"objects number: {len(scene.objects)}, walkers number: {len(scene.walkers)}\n"

        # 当前场景时间步                               当前场景时间戳
        f"timestep:{scene.timestep}, timestamp:{scene.timestamp}\n"

        # 当前场景中的物体碰撞（物体接触）       当前场景其他信息
        f"collision:{scene.collision}, info:{scene.info}")


# 函数5(新增version2)：重置场景
# 1重置桌子的宽度和高度 2清除生成的行人和物品 3重置关节角度、位置旋转
# 4清除碰撞信息 5重置场景中标记的物品
def Reset(scene_id=0):
    print('------------------Reset----------------------')
    scene = sim_client.Reset(GrabSim_pb2.ResetParams(scene=scene_id))
    print(scene)

    # 如果场景支持调整桌子
    # sim_client.Reset(GrabSim_pb2.ResetParams(scene = scene_id, adjust = True, height = 100.0, width = 100.0))"

# 函数6(新增version2)：关节控制
#0-3是躯干的4个关节
#4-6是脖子和头的3个关节
#7-13是左臂的7个关节
#14-20是右臂的7个关节
#每个关节都有不同的限位,参考限位图合理设置关节角度
def rotate_joints(scene_id = 0):
    print('------------------rotate_joints----------------------')
    #总共五个活动，每个活动设涉及到21个关节。
    action_list = [[0, 0, 0, 0, 0, 30, 0, 0, 0, 0, 0, 0, 0, 0, 36.0, -39.37, 37.2, -92.4, 4.13, -0.62, 0.4],
                   [0, 0, 0, 0, 0, 30, 0, 0, 0, 0, 0, 0, 0, 0, 36.0, -39.62, 34.75, -94.80, 3.22, -0.26, 0.85],
                   [0, 0, 0, 0, 0, 30, 0, 0, 0, 0, 0, 0, 0, 0, 32.63, -32.80, 15.15, -110.70, 6.86, 2.36, 0.40],
                   [0, 0, 0, 0, 0, 30, 0, 0, 0, 0, 0, 0, 0, 0, 28.18, -27.92, 6.75, -115.02, 9.46, 4.28, 1.35],
                   [0, 0, 0, 0, 0, 30, 0, 0, 0, 0, 0, 0, 0, 0, 4.09, -13.15, -11.97, -107.35, 13.08, 8.58, 3.33]]

    # 遍历活动列表action_list中的每一个活动value
    for values in action_list:
        #组装一个活动Action对象，包括（场景id，行动类型是旋转关节，旋转数值是value）
        action = GrabSim_pb2.Action(scene = scene_id, action = GrabSim_pb2.Action.ActionType.RotateJoints, values = values)

        #调用本地python仿真器对象sim_client的Do方法，向UE端传入每一个行动action对象
        scene = sim_client.Do(action)

        for i in range(7, 21):  # arm
            print(
                # 打印与胳膊相关的8-21个关节的，关节名称， 关节角度，                        关节坐标x，                      关节坐标y                   关节坐标z(距离地面高度)
                f"{scene.joints[i].name} angle:{scene.joints[i].angle} location:{scene.joints[i].location.X},{scene.joints[i].location.Y},{scene.joints[i].location.Z}"
            )

        for i in range(0, 10):  # 双手 hand
            print(
            # 打印与双手相关的    手指名称                      手指角度                          手指坐标x                  手指坐标y                          手指坐标z(距离地面高度)
                f"{scene.fingers[i].name} angle:{scene.fingers[i].angle} location:{scene.fingers[i].location[0].X},{scene.fingers[i].location[0].Y},{scene.fingers[i].location[0].Z}"
            )
        time.sleep(0.03)

# 函数7(新增version2)：重置躯干和双臂关节
def reset_joints(scene_id=0):
    print('------------------reset_joints----------------------')

    values = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]

    # 组装一个活动Action对象，包括（场景id，行动类型是旋转关节，旋转数值是value）
    action = GrabSim_pb2.Action(scene = scene_id, action = GrabSim_pb2.Action.ActionType.RotateJoints, values = values)

    # 调用本地python仿真器对象sim_client的Do方法，向UE端传入每一个行动action对象
    scene = sim_client.Do(action)

    for i in range(7, 21):  # arm
        print(
            # 打印与胳膊相关的8-21个关节的，关节名称， 关节角度，                        关节坐标x，                      关节坐标y                   关节坐标z(距离地面高度)
            f"{scene.joints[i].name} angle:{scene.joints[i].angle} location:{scene.joints[i].location.X},{scene.joints[i].location.Y},{scene.joints[i].location.Z}"
        )
    for i in range(0, 10):  # hand
        print(
            # 打印与双手相关的    手指名称                      手指角度                          手指坐标x                  手指坐标y                          手指坐标z(距离地面高度)
            f"{scene.fingers[i].name} angle:{scene.fingers[i].angle} location:{scene.fingers[i].location[0].X},{scene.fingers[i].location[0].Y},{scene.fingers[i].location[0].Z}"
        )

# 函数8(新增version2)：手指控制
#0-4是左手指关节
#5-9是右手指关节
#10根手指的关节限位都是[-6,45]
#在抓取物品时,可以根据需要微调关节角度,避免穿模或者手指变形的情况
def rotate_fingers(scene_id=0):
    print('------------------rotate_fingers----------------------')
    values = [-6, 0, 45, 45, 45, -6, 0, 45, 45, 45]
    # 组装一个活动Action对象，包括（场景id，行动类型是手指，旋转数值是value）
    action = GrabSim_pb2.Action(scene = scene_id, action = GrabSim_pb2.Action.ActionType.Finger, values = values)

    # 调用本地python仿真器对象sim_client的Do方法，向UE端传入每一个行动action对象
    scene = sim_client.Do(action)

    for i in range(7, 21):  # arm
        print(
            # 打印与胳膊相关的7-21个关节的，关节名称， 关节角度，                        关节坐标x，                      关节坐标y                   关节坐标z(距离地面高度)
            f"{scene.joints[i].name} angle:{scene.joints[i].angle} location:{scene.joints[i].location.X},{scene.joints[i].location.Y},{scene.joints[i].location.Z}"
        )
    for i in range(0, 10):  # hand
        print(
            # 打印与双手相关的    手指名称                      手指角度                          手指坐标x                  手指坐标y                          手指坐标z(距离地面高度)
            f"{scene.fingers[i].name} angle:{scene.fingers[i].angle} location:{scene.fingers[i].location[0].X},{scene.fingers[i].location[0].Y},{scene.fingers[i].location[0].Z}"
        )


# 函数9(新增version2)：重置手指关节
def reset_fingers(scene_id=0):
    print('------------------reset_fingers----------------------')
    values = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
    # 组装一个活动Action对象，包括（场景id，行动类型是手指，旋转数值是value）
    action = GrabSim_pb2.Action(scene = scene_id, action = GrabSim_pb2.Action.ActionType.Finger, values = values)

    # 调用本地python仿真器对象sim_client的Do方法，向UE端传入每一个行动action对象
    scene = sim_client.Do(action)

    for i in range(7, 21):  # arm
        print(
            # 打印与胳膊相关的7-21个关节的，关节名称， 关节角度，                        关节坐标x，                      关节坐标y                   关节坐标z(距离地面高度)
            f"{scene.joints[i].name} angle:{scene.joints[i].angle} location:{scene.joints[i].location.X},{scene.joints[i].location.Y},{scene.joints[i].location.Z}"
        )
    for i in range(0, 10):  # hand
        print(
            # 打印与双手相关的    手指名称                      手指角度                          手指坐标x                  手指坐标y                          手指坐标z(距离地面高度)
            f"{scene.fingers[i].name} angle:{scene.fingers[i].angle} location:{scene.fingers[i].location[0].X},{scene.fingers[i].location[0].Y},{scene.fingers[i].location[0].Z}"
        )

## 函数10(新增version2)：IK控制
#handNum=1是左手
#handNum=2是右手
#输入末端位置,IK控制胳膊移动到可达位置
def ik_control_joints(scene_id = 0):
    print('------------------ik_control_joints----------------------')
    # IK控制,双手
    HandPostureObject = [
        GrabSim_pb2.HandPostureInfos.HandPostureObject(handNum = 1, x = 30, y = 40, z = 80, roll = 0, pitch = 0, yaw = 0),
        GrabSim_pb2.HandPostureInfos.HandPostureObject(handNum = 2, x = -30, y = 40, z = 80, roll = 0, pitch = 0, yaw = 0)
    ]
    # # IK控制,左手
    # HandPostureObject = [
    #     GrabSim_pb2.HandPostureInfos.HandPostureObject(handNum = 1, x = 30, y = 40, z = 80, roll = 0, pitch = 0, yaw = 0)
    # ]
    # # IK控制,右手
    # HandPostureObject = [
    #     GrabSim_pb2.HandPostureInfos.HandPostureObject(handNum = 2, x = -30, y = 40, z = 80, roll = 0, pitch = 0, yaw = 0)
    # ]
    sim_client.GetIKControlInfos(GrabSim_pb2.HandPostureInfos(scene = scene_id, handPostureObjects = HandPostureObject))


if __name__ == '__main__':
    map_id = 11  # 地图编号
    scene_num = 1  # 场景数量

    print('------------ 初始化加载场景 ------------')
    Init()# 函数1(新增version2)：初始化，卸载已经加载的关卡，清除所有机器人
    AcquireAvailableMaps()# 函数2(新增version2)：获取当前可加载的地图信息(地图名字、地图尺寸)
    SetWorld(map_id, scene_num)# 函数3(新增version2)：获取当前可加载的地图信息(地图名字、场景数量)
    time.sleep(5.0)#延时和等待5秒

    for i in range(scene_num):
        print('------------ 场景操作 ------------')
        Observe(i)# 函数4(新增version2)：返回场景的状态信息
        Reset(i)# 函数5(新增version2)：重置场景

        print('------------ 关节控制 ------------')
        Reset(i)# 函数5(新增version2)：重置场景
        time.sleep(1.0)#延时和等待5秒
        rotate_joints(i)# 函数6(新增version2)：关节控制
        time.sleep(1.0)#延时和等待1秒
        reset_joints(i)# 函数6(新增version2)：关节控制
        time.sleep(1.0)#延时和等待1秒
        rotate_fingers(i)# 函数8(新增version2)：手指控制
        time.sleep(1.0)#延时和等待1秒
        reset_fingers(i)# 函数8(新增version2)：手指控制
        time.sleep(1.0)#延时和等待1秒
        ik_control_joints(i)# 函数10(新增version2)：IK控制
