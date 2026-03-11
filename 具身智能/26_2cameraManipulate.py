"""

"""
'''

彩色相机	
在机器人头部、胸部、腰部添加彩色相机，能实时获取彩色图	
sim_client.Capture(GrabSim_pb2.CameraList(cameras = [GrabSim_pb2.CameraName.Head_Color], scene = scene_id))

深度相机	
在机器人头部、胸部、腰部添加深度相机，能实时获取深度图	
sim_client.Capture(GrabSim_pb2.CameraList(cameras = [GrabSim_pb2.CameraName.Head_Depth], scene = scene_id))

分割相机	
能将视野中的不同种类的模型对应到特定id，写入头部分割相机的像素点上	
sim_client.Capture(GrabSim_pb2.CameraList(cameras = [GrabSim_pb2.CameraName.Head_Segment], scene = scene_id))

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


# 函数16(新增version2)：重置场景根据传入的部位名字，获取相机数据
def get_camera(part, scene_id=0):
    print('------------------get_camera----------------------')
    # 组装一个相机列表对象（包括 想要生成的一个或者多个相机类型，场景id）
    action = GrabSim_pb2.CameraList(cameras=part, scene=scene_id)

    #调用本地python仿真器对象sim_client的Capture方法，向UE端传入一个相机列表对象对象，在场景中使用Capture方法进行拍照获取图像
    return sim_client.Capture(action)


# 函数17(新增version2)：显示相机画面
def show_image(img_data):
    print('------------------show_image----------------------')
    #获取第0张照片
    im = img_data.images[0]
    #使用numpy(np) 数值类型矩阵的frombuffer，将im.data以流的形式（向量的形式）读入，在变型reshape成三位矩阵的形式(长度，宽度，深度)即三阶张量
    d = np.frombuffer(im.data, dtype=im.dtype).reshape((im.height, im.width, im.channels))
    #matplotlib中的plt方法 对矩阵d 进行图形绘制，如果 深度相机拍摄的带深度的图片（图片名字中有depth信息），则转换成黑白图即灰度图
    plt.imshow(d, cmap="gray" if "depth" in im.name.lower() else None)
    #图像展示在屏幕上
    plt.show()

def navigation_move(scene_id=0, map_id=0):
    print('------------------navigation_move----------------------')
    scene = sim_client.Observe(GrabSim_pb2.SceneID(value=scene_id))# 函数4(新增version2)：返回场景的状态信息
    walk_value = [scene.location.X, scene.location.Y, scene.rotation.Yaw] ##walk_value是当前机器人在场景中的xy坐标和正面朝向的角度 (X，Y, rotation)
    print("position:", walk_value)

    if map_id == 11:  # coffee
        #人为设定基于机器人当前位置移动到哪一些相对位置(相对于机器人当前位置的横坐标偏移和纵坐标偏移)
        v_list = [[0, 880], [250, 1200], [-55, 750], [70, -200]]
    #如果是其他场景，则机器人保持在原地不移动
    else:
        v_list = [[0.0, 0.0]]

    for walk_v in v_list:
        #给每一个机器人移动目标位置（x,y） 增加 （移动的方向，移动速度，目标点若发生不可达则机器人搜索最近可达点的范围)
        #                 即 [scene.rotation.Yaw - 90, 600, 100]
        #TIPS: 解释：目标点若发生不可达则机器人搜索最近可达点的范围？
        # 以100为例子。表示 如果目标不可达，则以目标点为圆心，半径100的范围内搜索到最近可达点，移动到那个位置作为终点）
        walk_v = walk_v + [scene.rotation.Yaw - 90, 1000, 0]


        print("walk_v", walk_v)
        #把机器人移动所需要的信息全部组装成一个行动Action对象(场景id，行动类型WalkTo，行动坐标)
        action = GrabSim_pb2.Action(scene=scene_id, action=GrabSim_pb2.Action.ActionType.WalkTo, values=walk_v)

        #仿真器客户端python端 发送行动指令到UE端(RDK端)
        scene = sim_client.Do(action)

        #打印返回的场景信息
        print(scene.info)


if __name__ == '__main__':
    map_id = 11  # 地图编号
    scene_num = 1  # 场景数量

    print('------------ 初始化加载场景 ------------')
    Init()# 函数1(新增version2)：初始化，卸载已经加载的关卡，清除所有机器人
    AcquireAvailableMaps()# 函数2(新增version2)：获取当前可加载的地图信息(地图名字、地图尺寸)
    SetWorld(map_id, scene_num)# 函数3(新增version2)：获取当前可加载的地图信息(地图名字、场景数量)
    time.sleep(5.0)

    for i in range(scene_num):
        print('------------ 场景操作 ------------')
        Observe(i)# 函数4(新增version2)：返回场景的状态信息
        Reset(i)# 函数5(新增version2)：重置场景

        print('------------ 相机捕获 ------------')
        Reset(i)# 函数5(新增version2)：重置场景
        time.sleep(1.0)
        navigation_move(i, map_id)
        # 对于头部每一种相机      （             机器人头部的彩色相机  ，机器人头部的深度相机 ，
        for camera_name in [GrabSim_pb2.CameraName.Head_Color, GrabSim_pb2.CameraName.Head_Depth,
                            #机器人头部的带有图像分割功能相机）
                            GrabSim_pb2.CameraName.Head_Segment]:
            # 使用相机进行拍照
            img_data = get_camera([camera_name], i)
            # 展示照片
            show_image(img_data)

        # 对于胸部每一种相机      （             机器人胸部的彩色相机  ，机器人胸部的深度相机 ，
        for camera_name in [GrabSim_pb2.CameraName.Chest_Color, GrabSim_pb2.CameraName.Chest_Depth]:
            # 使用相机进行拍照
            img_data = get_camera([camera_name], i)
            # 展示照片
            show_image(img_data)
        # 对于腰部每一种相机      （             机器人腰部的彩色相机  ，机器人腰部的深度相机 ，
        for camera_name in [GrabSim_pb2.CameraName.Waist_Color, GrabSim_pb2.CameraName.Waist_Depth]:
            # 使用相机进行拍照
            img_data = get_camera([camera_name], i)
            # 展示照片
            show_image(img_data)



