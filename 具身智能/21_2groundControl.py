'''
'''
'''

场景操作


新增注释version2：
功能1：初始化场景	
卸载已经加载的关卡，清除所有机器人	
sim_client.Init(GrabSim_pb2.NUL())

新增注释version2：
功能2：获取地图信息	
获取当前可加载的地图信息(地图名字，地图尺寸)	
AvailableMaps = sim_client.AcquireAvailableMaps(GrabSim_pb2.NUL())
print(AvailableMaps)

修改注释version2
功能3：加载场景	
加载场景	"可以加载指定场景，咖啡厅，餐厅，养老院等“，例如
mapid=4是咖啡厅ginger1.0  (上一版本注释：咖啡厅 mapID=3)	
mapid=11是咖啡厅ginger2.0"(上一版本注释：咖啡厅 mapID=3)	
sim_client.SetWorld(GrabSim_pb2.BatchMap(count = scene_num, mapID = map_id))

注释不变
功能4：并行训练	
可以支持同时加载多个场景，同时开始训练	
sim_client.SetWorld(GrabSim_pb2.BatchMap(count=scene_num, mapID=map_id))  #  scene_num > 1

修改注释version2(将version1中的功能4和功能5合二为一)
功能5：获取环境状态信息		
1、返回机器人的位置和旋转
2、返回各个关节的名字和旋转
3、返回场景中标记的物品信息(名字、类型、位置、旋转)
4、返回场景中行人的信息(名字、位置、旋转、速度)
5、返回机器人手指和双臂的碰撞信息"	
scene = sim_client.Observe(GrabSim_pb2.SceneID(value = scene_id)
print(scene)
print(scene.collision)

新增注释version2：
功能6：重置场景	
1、重置桌子的宽度和高度
2、清除生成的行人和物品
3、重置关节角度、位置旋转
4、清除碰撞信息
5、重置场景中标记的物品
	
sim_client.Reset(GrabSim_pb2.ResetParams(scene = scene_id)) 

# 如果场景支持调整桌子
sim_client.Reset(GrabSim_pb2.ResetParams(scene = scene_id, adjust = True, height = 100.0, width = 100.0))

'''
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
channel = grpc.insecure_channel('localhost:30001',options = [
            ('grpc.max_send_message_length', 1024*1024*1024),
            ('grpc.max_receive_message_length', 1024*1024*1024)
        ])

#根据上述设置channel，创建连接，python端和UE端的接口对象
sim_client = GrabSim_pb2_grpc.GrabSimStub(channel)
# 后续python端和UE端的交互，都通过sim_client发送和接受

#函数1(新增version2)：初始化，卸载已经加载的关卡，清除所有机器人
def Init():
    sim_client.Init(GrabSim_pb2.NUL())


#函数2(新增version2)：获取当前可加载的地图信息(地图名字、地图尺寸)
def AcquireAvailableMaps():
    AvailableMaps = sim_client.AcquireAvailableMaps(GrabSim_pb2.NUL())
    print(AvailableMaps)

#函数3(新增version2)：加载地图(地图名字、地图数量)
#         根据mapID加载指定地图  如果scene_num>1,则根据地图尺寸偏移后加载多个相同地图。这样就可以在一个关卡中训练多个地图
def SetWorld(map_id = 0, scene_num = 1):
    print('------------------SetWorld----------------------')
    world = sim_client.SetWorld(GrabSim_pb2.BatchMap(count = scene_num, mapID = map_id))

#函数4(新增version2)：返回场景的状态信息
#1返回机器人的位置和旋转 2返回各个关节的名字和旋转 3返回场景中标记的物品信息(名字、类型、位置、旋转)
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
        
        #当前场景中的物体碰撞（物体接触）       当前场景其他信息
        f"collision:{scene.collision}, info:{scene.info}")

#函数5(新增version2)：重置场景
# 1重置桌子的宽度和高度 2清除生成的行人和物品 3重置关节角度、位置旋转
# 4清除碰撞信息 5重置场景中标记的物品
def Reset(scene_id = 0):
    print('------------------Reset----------------------')
    scene = sim_client.Reset(GrabSim_pb2.ResetParams(scene = scene_id))
    print(scene)

    # 如果场景支持调整桌子
    # sim_client.Reset(GrabSim_pb2.ResetParams(scene = scene_id, adjust = True, height = 100.0, width = 100.0))"


if __name__ == '__main__':
    map_id = 11  # 地图编号11：咖啡厅
    scene_num = 1  # 场景数量

    print('------------ 初始化加载场景 ------------')
    Init() #函数1(新增version2)：初始化，卸载已经加载的关卡，清除所有机器人
    AcquireAvailableMaps() #函数2(新增version2)：获取当前可加载的地图信息(地图名字、地图尺寸)
    SetWorld(map_id, scene_num)#函数3(新增version2)：获取当前可加载的地图信息(地图名字、地图尺寸)
    time.sleep(5.0) #等待5秒

    for i in range(scene_num):
        print('------------ 场景操作 ------------')
        Observe(i) #函数4(新增version2)：返回场景的状态信息
        Reset(i) #函数5(新增version2)：重置场景

