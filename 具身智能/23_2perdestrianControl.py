"""
"""
"""

添加行人	在可以到达的位置上生成NPC(功能与version1相同)	
sim_client.AddWalker(GrabSim_pb2.WalkerList(walkers = [GrabSim_pb2.WalkerList.Walker(id = i, pose = GrabSim_pb2.Pose(X = start_x, Y = start_y, Yaw = start_yaw))], scene = scene_id))

删除指定id的行人	删除场景中指定id的行人(功能与version1相同)	
sim_client.RemoveWalkers(GrabSim_pb2.RemoveList(IDs = [walker1_id, walker2_id], scene = scene_id)) 

清除所有行人	清除场景中生成的所有行人(功能与version1相同)		
sim_client.CleanWalkers(GrabSim_pb2.SceneID(value = scene_id))

控制行人	设置行人移动速度和目标点(功能与version1相同)		
sim_client.ControlWalkers(GrabSim_pb2.WalkerControls(controls = [GrabSim_pb2.WalkerControls.WControl(id = i, autowalk = is_autowalk, speed = 200, pose = GrabSim_pb2.Pose(X = end_x, Y = end_y, Yaw = end_yaw))], scene = scene_id))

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


# 函数3(新增version2)：加载地图(地图名字、场景数量)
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

# 函数6(新增version2)：添加NPC
#1.id可以参考模型资源表设置不同角色
#2.pose表示NPC的初始位置旋转(X,Y,Yaw)
#3.先判断当前点位是否可达,只有可达的位置才能初始化NPC,显示unreachable的地方不能初始化NPC
def add_walkers(scene_id=0):
    print('------------------add_walkers----------------------')
    #想要创建的行人初始化所在的位置
    walker_loc = [[0, 880], [250, 1200], [-55, 750], [70, -200]]

    walker_list = []
    for i in range(len(walker_loc)):
        #给每一个初始化的行人的开始坐标（x,y） 增加 （移动的方向，移动速度，目标点若发生不可达则行人搜索最近可达点的范围)
        #TIPS: 解释：目标点若发生不可达则行人搜索最近可达点的范围？
        # 以100为例子。表示 如果目标不可达，则以目标点为圆心，半径100的范围内搜索到最近可达点，移动到那个位置作为终点）

        #（移动的方向，移动速度，目标点若发生不可达则行人搜索最近可达点的范围) （0, 0, 100）
        loc = walker_loc[i] + [3, 10, 100]

        #把行人移动所需要的信息全部组装成一个行动Action对象(场景id，行动类型WalkTo，行动坐标)
        action = GrabSim_pb2.Action(scene=scene_id, action=GrabSim_pb2.Action.ActionType.WalkTo, values=loc)

        #仿真器客户端python端 发送行动指令到UE端(RDK端)
        scene = sim_client.Do(action)

        #打印返回的场景信息
        print(scene.info)


        if (str(scene.info).find('unreachable') > -1):
            print('当前位置不可达,无法初始化NPC')
        else:
            # 将每条行动信息加入 一个walker_list列表对象
            walker_list.append(GrabSim_pb2.WalkerList.Walker(id=i, pose=GrabSim_pb2.Pose(X=loc[0], Y=loc[1], Yaw=90)))

    #只有可达的位置才能成功初始化行人，显示unreachable的地方不能初始化行人
    scene = sim_client.AddWalker(GrabSim_pb2.WalkerList(walkers=walker_list, scene=scene_id))
    return scene

# 函数7(新增version2)：控制NPC(移动)
#1.id表示NPC创建时的顺序id,从0开始计算
#2.autowalk表示NPC是否自由移动
#3.speed表示NPC移动速度
#4.pose表示NPC的终止位置
def control_walkers(scene_id=0):
    print('------------------control_walkers----------------------')
    #获取场景中的信息，包括行人、机器人、其他物体
    scene = sim_client.Observe(GrabSim_pb2.SceneID(value=scene_id))

    #    #预先给定 希望四个行人 行动到的终点位置
    walker_loc = [[-55, 750], [70, -200], [250, 1200], [0, 880]]
    controls = []

    #for循环遍历，获取当前场景中的4个行人
    for i in range(len(scene.walkers)):
        #依次获取 希望每个行人行动到的终点位置
        loc = walker_loc[i]

        #pose 表示行人的终止位置姿态（x，y，正面朝向）"
        pose = GrabSim_pb2.Pose(X=loc[0], Y=loc[1], Yaw=180)

        # 在python列表对象controls中，添加组装成的行人控制对象，包括（行人id，是否随机行走，行走速度，行走终点）
        controls.append(GrabSim_pb2.WalkerControls.WControl(id=i, autowalk=False, speed=200, pose=pose))

    #使用本地python端sim_client中的控制行人方法ControlWalkers，
    # 向UE发送组装成GrabSim_pb2.WalkerControls类型的（行人控制信息controls，场景id scene_id）
    scene = sim_client.ControlWalkers(GrabSim_pb2.WalkerControls(controls=controls, scene=scene_id))
    return scene

# 函数8(新增version2)：清除指定id的NPC
#1、IDs为要清除的NPCid,数组可以填写多个id
#2、如果中间id的NPC被清除,后面NPC的id应该-1,才是新的NPCid
def remove_walkers(scene_id=0, id_list=[0]):
    print('------------------remove_walkers----------------------')
    remove_id_list = id_list
    #使用本地python端sim_client的RemoveWalkers方法，向UE端发送删除行人信息（IDs=要删除的行人id组成的列表，场景id为0）
    scene = sim_client.RemoveWalkers(GrabSim_pb2.RemoveList(IDs=remove_id_list, scene=scene_id))
    return scene

# 函数9(新增version2)：清除全部生成的NPC
#1、IDs为要清除的NPCid,数组可以填写多个id
#2、如果中间id的NPC被清除,后面NPC的id应该-1,才是新的NPCid
def clean_walkers(scene_id=0):
    print('------------------clean_walkers----------------------')
    #使用本地python端sim_client的CleanWalkers方法，向UE端发送删除行人信息（场景id为1）
    scene = sim_client.CleanWalkers(GrabSim_pb2.SceneID(value=scene_id))
    return scene


if __name__ == '__main__':
    map_id = 11  # 地图编号: 11: 咖啡厅
    scene_num = 1  # 场景数量

    print('------------ 初始化加载场景 ------------')
    Init()# 函数1(新增version2)：初始化，卸载已经加载的关卡，清除所有机器人
    AcquireAvailableMaps()# 函数2(新增version2)：获取当前可加载的地图信息(地图名字、地图尺寸)
    SetWorld(map_id, scene_num)# 函数3(新增version2)：获取当前可加载的地图信息(地图名字、场景数量)
    time.sleep(5.0) #延时5秒

    for i in range(scene_num):
        print('------------ 场景操作 ------------')
        Observe(i) # 函数4(新增version2)：返回场景的状态信息
        Reset(i) # 函数5(新增version2)：重置场景


        print('------------ NPC控制 ------------')
        Reset(i)# 函数5(新增version2)：重置场景
        time.sleep(1.0) #延时1秒，等待加载
        add_walkers(i)# 函数6(新增version2)：添加NPC
        time.sleep(1.0) #延时1秒，等待加载
        control_walkers(i)# 函数7(新增version2)：控制NPC(移动)
        time.sleep(10.0)#延时10秒，等待加载
        remove_walkers(i, id_list=[0])# 函数8(新增version2)：清除指定id的NPC
        time.sleep(1.0)#延时1秒，等待加载
        clean_walkers(i)
