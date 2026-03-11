"""

"""
"""
添加物品	在指定位置生成对应物品	
obj_list = [GrabSim_pb2.ObjectList.Object(x = 0, y = 0, z = 0, roll = 0, pitch = 0, yaw = 0, type=0)]
sim_client.AddObjects(GrabSim_pb2.ObjectList(objects = obj_list, scene = scene_id))

清除指定物品	清除指定id的物品	
remove_obj_list = [0]
sim_client.RemoveObjects(GrabSim_pb2.RemoveList(IDs = remove_obj_list, scene = scene_id))


清除所有物品	清除所有生成的物品	
sim_client.CleanObjects(GrabSim_pb2.SceneID(value = scene_id))

抓取瓶装物品	
判断手和物品的相对位置关系，若复合抓取标准则可以使用吸附的方式抓住物品
sim_client.Do(GrabSim_pb2.Action(sceneID = scene_id, action = GrabSim_pb2.Action.Grasp, values = [hand_id, obj_id]))

松开瓶装物品	
调整手指关节角度到零位，同时打开抓取物品物理，使其能自然落下	
sim_client.Do(GrabSim_pb2.Action(sceneID = scene_id, action = GrabSim_pb2.Action.Release, values = [hand_id]))

"""

#!/usr/bin/env python3
# -*- encoding: utf-8 -*-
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



## 函数11(新增version2)：IK控制生成物品
#1、x,y,z物品生成位置
#2、roll,pitch,yaw物品旋转
#3、type为物品类别,从0开始,参考物品名字列表和模型资源列表查找需要的物品
def gen_objs(scene_id=0, h=80):
    print('------------------gen_objs----------------------')
    #获取当前场景中所有物体包括机器人的信息
    scene = sim_client.Observe(GrabSim_pb2.SceneID(value=scene_id))

    #获取机器人当前位置坐标（x,y,z）
    ginger_loc = [scene.location.X, scene.location.Y, scene.location.Z]

    #物体列表总共5件物品
    obj_list = [
        GrabSim_pb2.ObjectList.Object(x=ginger_loc[0] - 90, y=ginger_loc[1] + 10, z=h, roll=0, pitch=0, yaw=0, type=0),
        GrabSim_pb2.ObjectList.Object(x=ginger_loc[0] - 80, y=ginger_loc[1] + 15, z=h, roll=0, pitch=0, yaw=0, type=1),
        GrabSim_pb2.ObjectList.Object(x=ginger_loc[0] - 70, y=ginger_loc[1] + 20, z=h, roll=0, pitch=0, yaw=0, type=2),
        GrabSim_pb2.ObjectList.Object(x=ginger_loc[0] - 60, y=ginger_loc[1] + 25, z=h, roll=0, pitch=0, yaw=0, type=3),
        #        #物品3               （物体生成位置横坐标，      物体生成位置纵坐标，   物品生成位置高度，
        GrabSim_pb2.ObjectList.Object(x=ginger_loc[0] - 33, y=ginger_loc[1] - 11, z=h + 16, roll=0, pitch=0, yaw=0,
                                      #物品生成类型 是 7）
                                      type=7)
    ]
    # 调用本地python仿真器对象sim_client的AddObjects方法，向UE端传入物品列表obj_list对象
    scene = sim_client.AddObjects(GrabSim_pb2.ObjectList(objects=obj_list, scene=scene_id))
    print(scene)


#函数12：清除指定id物品
#1、IDs为要清除的物品id
#2、如果中间物品被清除,后面物品的id应该-1,才是新的物品id
def remove_objs(scene_id=0, id_list=[0]):
    print('------------------remove_objs----------------------')
    #要删除的物体列表  id_list
    remove_obj_list = id_list

    # 调用本地python仿真器对象sim_client的RemoveObjects方法，
    #                        向UE端传入RemoveList对象，包括要删除的物品列表remove_obj_list对象，场景id为0:
    scene = sim_client.RemoveObjects(GrabSim_pb2.RemoveList(IDs=remove_obj_list, scene=scene_id))


#函数13：清除全部生成的物品
#1、如果手中有吸附的物品也会别清除,但手指关节不会被还原
def clean_objs(scene_id=0):
    print('------------------clean_objs----------------------')
    #调用本地python仿真器对象sim_client的CleanObjects方法，向UE端传入要删除的场景id
    scene = sim_client.CleanObjects(GrabSim_pb2.SceneID(value=scene_id))


#函数14：抓取指定id物品
#1、hand_id=0是左手,=1是右手
#2、obj_id是物品id,从0开始计算
#3、如果当前物品id=5,id=2的物品被清除后,当前的物品id将-1变为4
#4、如果id错误是没法将物品吸附到手上的
def grasp_obj(hand_id, obj_id, scene_id=0):
    print('------------------grasp_obj----------------------')
    #组装一个GrabSim_pb2.Action类的对象, 包括（场景id，行动类型为抓取，值包括手的id和 物体场景id）
    action = GrabSim_pb2.Action(scene=scene_id, action=GrabSim_pb2.Action.ActionType.Grasp, values=[hand_id, obj_id])
    #调用本地python仿真器对象sim_client的Do，向UE端发送要执行的行动action
    scene = sim_client.Do(action)



#函数15：释放手中的物品
#1、hand_id=0是左手,=1是右手
#2、手指关节将还原为初始状态
#3、吸附在手中的物品将模拟物理从手中掉落
def release_obj(hand_id, scene_id=0):
    print('------------------release_obj----------------------')
    #组装一个GrabSim_pb2.Action类的对象, 包括（场景id，行动类型为释放，值包括手的id和 手的id）
    action = GrabSim_pb2.Action(scene=scene_id, action=GrabSim_pb2.Action.ActionType.Release, values=[hand_id])

    #调用本地python仿真器对象sim_client的Do，向UE端发送要执行的行动action
    scene = sim_client.Do(action)


if __name__ == '__main__':
    map_id = 11  # 地图编号
    scene_num = 1  # 场景数量

    print('------------ 初始化加载场景 ------------')
    Init()# 函数1(新增version2)：初始化，卸载已经加载的关卡，清除所有机器人
    AcquireAvailableMaps()# 函数2(新增version2)：获取当前可加载的地图信息(地图名字、地图尺寸)
    SetWorld(map_id, scene_num)# 函数3(新增version2)：获取当前可加载的地图信息(地图名字、场景数量)
    time.sleep(5.0) #延时和等待5秒

    for i in range(scene_num):
        print('------------ 场景操作 ------------')
        Observe(i)# 函数4(新增version2)：返回场景的状态信息
        Reset(i)# 函数9(新增version2)：重置手指关节

        print('------------ 物品操作 ------------')
        Reset(i)# 函数9(新增version2)：重置手指关节
        time.sleep(1.0)#延时和等待1秒
        gen_objs(i, 83)# 函数10(新增version2)：IK控制生成物品
        time.sleep(1.0)#延时和等待1秒
        remove_objs(i, id_list=[0])
        time.sleep(1.0)#延时和等待1秒
        rotate_joints(i)# 函数6(新增version2)：关节控制
        time.sleep(1.0)#延时和等待1秒
        grasp_obj(1, 3, i)#函数13：抓取指定id物品
        time.sleep(1.0)#延时和等待1秒
        rotate_joints(i)# 函数6(新增version2)：关节控制
        time.sleep(1.0)#延时和等待1秒
        release_obj(1, i)#函数14：释放手中的物品
        time.sleep(1.0)#延时和等待1秒
        clean_objs(i)#函数12：清除全部生成的物品
