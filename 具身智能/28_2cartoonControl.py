"""

"""
"""
做咖啡	"输入任务类型 type=1，播放对应动作，输入对应的 action
1：拿咖啡杯放入咖啡机，2：操作咖啡机，3：取出咖啡杯，4：放下咖啡杯。
scene = sim_client.ControlRobot(GrabSim_pb2.ControlInfo(scene = scene_id, type = 1, action = 1))

倒水	"输入任务类型 type=2，播放对应动作，输入对应的 action
1、拿起杯子，2、拿起水壶，3、倒水，4、放下水壶，5、放下杯子。"	
scene = sim_client.ControlRobot(GrabSim_pb2.ControlInfo(scene = scene_id, type = 2, action = 1))

夹点心	"输入任务类型 type=3，播放对应动作，输入对应的 action
1、打开点心窗户，2、拿起盘子，3、拿起夹子，4、夹起点心，5、放下夹子，6、放下盘子，7、关上窗户。"	
scene = sim_client.ControlRobot(GrabSim_pb2.ControlInfo(scene = scene_id, type = 3, action = 1))

拖地	"输入任务类型 type=4，播放对应动作，输入对应的 action
1、拿起拖地机，2、拖地，3、拖地，4、放下拖地机。"	
scene = sim_client.ControlRobot(GrabSim_pb2.ControlInfo(scene = scene_id, type = 4, action = 1))

擦桌子	"输入任务类型 type=5，播放对应动作，输入对应的 action
1、拿起抹布，2、擦桌子，3、放下抹布。"	
scene = sim_client.ControlRobot(GrabSim_pb2.ControlInfo(scene = scene_id, type = 5, action = 1)

开关灯	"输入任务类型 type=6，播放对应动作，输入对应的 action
1、开筒灯，2、关筒灯，3、开大厅灯，4、关大厅灯"	
scene = sim_client.ControlRobot(GrabSim_pb2.ControlInfo(scene = scene_id, type = 6, action = 1)

搬椅子	"输入任务类型 type=7，播放对应动作，输入对应的 action
1、搬椅子，2、放椅子。"	
scene = sim_client.ControlRobot(GrabSim_pb2.ControlInfo(scene = scene_id, type = 7, action = 1)

控制窗帘	"输入任务类型 type=8，播放对应动作，输入对应的 action
1、关闭窗帘，2、打开窗帘。"	
scene = sim_client.ControlRobot(GrabSim_pb2.ControlInfo(scene = scene_id, type = 8, action = 1)

重置任务	中途换任务或者再次执行任务，需要执行重置任务，恢复场景，重置一些状态	
scene = sim_client.ControlRobot(GrabSim_pb2.ControlInfo(scene = scene_id, type = 0, action = 0))

文字冒泡	播放指定文字的内容	
scene = sim_client.ControlRobot(GrabSim_pb2.ControlInfo(scene = scene_id, type = 0, action = 1, content = "你好"))

获取任务状态	"获取当前任务状态
TaskState:{""Type"":""1"",""Action"":""3"",""ActionState"":""Success"",""TypeState"":""Undone""}
TaskState:{""Type"":""1"",""Action"":""4"",""ActionState"":""Success"",""TypeState"":""Done""}
scene = sim_client.ControlRobot(GrabSim_pb2.ControlInfo(scene = scene_id, type = 0, action = 2))
"""
# !/usr/bin/env python3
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

# 设置本地端口号，每次通信能够发送数据量大小和接受的数据量大小
channel = grpc.insecure_channel('localhost:30001', options=[
    ('grpc.max_send_message_length', 1024 * 1024 * 1024),
    ('grpc.max_receive_message_length', 1024 * 1024 * 1024)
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


#函数18(新增version2)： 移动到任务可执行区域内
def move_task_area(task_type=0, scene_id=0):
    ##函数Observe是sim_client对象自带的方法：返回场景的状态信息
    #1返回机器人的位置和旋转 2返回各个关节的名字和旋转 3返回场景中标记的物品信息(名字、类型、位置、旋转)
    # 4返回场景中行人的信息(名字、位置、旋转、速度) 5返回机器人手指和双臂的碰撞信息
    scene = sim_client.Observe(GrabSim_pb2.SceneID(value=scene_id))

    #walk_value是当前机器人在场景中的xy坐标和正面朝向的角度(X，Y, rotation)
    walk_value = [scene.location.X, scene.location.Y, scene.rotation.Yaw]
    print('------------------move_task_area----------------------')
    print("position:", walk_value)

    # 人为设定基于机器人当前位置移动到哪一些相对位置(相对于机器人当前位置的横坐标偏移和纵坐标偏移)
    if task_type == 1:
        v_list = [[250.0, 310.0]]
    elif task_type == 2:
        v_list = [[-70.0, 480.0]]
    elif task_type == 3:
        v_list = [[250.0, 630.0]]
    elif task_type == 4:
        v_list = [[-70.0, 740.0]]
    elif task_type == 5:
        v_list = [[260.0, 1120.0]]
    elif task_type == 6:
        v_list = [[300.0, -220.0]]
    elif task_type == 7:
        v_list = [[0.0, -70.0]]
    else:
        v_list = [[0, 0]]

    for walk_v in v_list:
        # 给每一个机器人移动目标位置（x,y） 增加 （移动的方向，移动速度，目标点若发生不可达则机器人搜索最近可达点的范围) 即 [scene.rotation.Yaw - 90, 600, 100]
        # TIPS: 解释：目标点若发生不可达则机器人搜索最近可达点的范围？
        # 以100为例子。表示 如果目标不可达，则以目标点为圆心，半径100的范围内搜索到最近可达点，移动到那个位置作为终点）
        walk_v = walk_v + [scene.rotation.Yaw, 60, 0]
        print("walk_v:", walk_v)

        #把机器人移动所需要的信息全部组装成一个行动Action对象(场景id，行动类型WalkTo，行动坐标)
        action = GrabSim_pb2.Action(scene=scene_id, action=GrabSim_pb2.Action.ActionType.WalkTo, values=walk_v)

        #仿真器客户端python端 发送行动指令到UE端(RDK端)
        scene = sim_client.Do(action)
        print(scene.info)

#函数18(新增version2)： 根据任务类型，执行对应的子任务，返回当前子任务执行情况
def control_robot_action(scene_id=0, type=0, action=0, message="你好"):
    #调用本地python仿真器对象sim_client的ControlRobot方法，向UE端传入一个控制信息ControlInfo对象，包括（场景id，行动类型，行动步骤，显示的文字）
    #返回当前子任务执行情况对象scene
    scene = sim_client.ControlRobot(GrabSim_pb2.ControlInfo(scene=scene_id, type=type, action=action, content=message))
    #将scene中的info属性，先转换成字符串类型，再调用字符串对象的find方法，查看"Action Success"字符子串是否在其中
    if (str(scene.info).find("Action Success") > -1):
        #查找到，说明任务执行成功，返回True
        print(scene.info)
        return True
    else:
        #没查找到，说明任务执行失败，返回False
        print(scene.info)
        return False


if __name__ == '__main__':
    map_id = 11  # 地图编号
    scene_num = 1  # 场景数量

    Init()# 函数1(新增version2)：初始化，卸载已经加载的关卡，清除所有机器人
    AcquireAvailableMaps()#函数1：场景初始化和场景重置
    SetWorld(map_id, scene_num)# 函数3(新增version2)：获取当前可加载的地图信息(地图名字、场景数量)

    time.sleep(5.0)#延迟和等待加载5秒

    for i in range(scene_num):
        # 文字冒泡
        control_robot_action(i, 0, 1, "你好，欢迎光临")

        # 制作咖啡
        move_task_area(1)#移动到任务1 可执行区域内

        # 控制机器人行动（场景id，行动类型0是头部显示文字，行动步骤1，显示的文字）
        control_robot_action(i, 0, 1, "开始制作咖啡")

        # 控制机器人行动（场景id，行动类型1是制作咖啡，行动步骤制作咖啡步骤1）
        result = control_robot_action(i, 1, 1) #制作咖啡，第1步

        #控制机器人行动（场景id，行动类型，行动步骤，显示默认提示文字）
        control_robot_action(i, 0, 2)

        # 如果制作咖啡第1步成功，则继续步骤2，3,4，否则显示"制作咖啡失败"
        if (result):
            control_robot_action(i, 1, 2) #制作咖啡步骤2
            control_robot_action(i, 0, 2) #提示2
            control_robot_action(i, 1, 3)# 制作咖啡步骤3
            control_robot_action(i, 0, 2) #提示3
            control_robot_action(i, 1, 4)# 制作咖啡步骤4
            control_robot_action(i, 0, 2) #提示4
            control_robot_action(i, 0, 1, "咖啡制作结束")#文字提示
        else:
            control_robot_action(i, 0, 1, "咖啡制作失败")#文字提示

        # 倒水
        move_task_area(2) #移动到任务2 可执行区域内
        # 控制机器人行动（场景id，行动类型，行动步骤，显示的文字）
        control_robot_action(i, 0, 1, "开始倒水")

        # 控制机器人行动（场景id，行动类型2，行动步骤1）
        result = control_robot_action(i, 2, 1)#倒水第1步成功

        #控制机器人行动（场景id，行动类型，行动步骤，显示默认提示文字）
        control_robot_action(i, 0, 2)

        # 如果倒水第1步成功，则继续步骤2，3，4，5，否则显示"倒水失败"
        if (result):
            control_robot_action(i, 2, 2) #倒水步骤2
            control_robot_action(i, 0, 2)#文字提示2
            control_robot_action(i, 2, 3) #倒水步骤3
            control_robot_action(i, 0, 2)#提示2
            control_robot_action(i, 2, 4) #倒水步骤4
            control_robot_action(i, 0, 2)#提示2
            control_robot_action(i, 2, 5) #倒水步骤5
            control_robot_action(i, 0, 2)#提示2
            control_robot_action(i, 0, 1, "倒水结束")#文字提示
        else:
            control_robot_action(i, 0, 1, "倒水失败")#文字提示

        # 夹点心
        move_task_area(3) #移动到任务3 可执行区域内

        # 控制机器人行动（场景id，行动类型0是头部显示文字，行动步骤1，显示的文字）
        control_robot_action(i, 0, 1, "开始夹点心")

        # 控制机器人行动（场景id，行动类型3是夹点心，行动步骤1第一步）
        result = control_robot_action(i, 3, 1)

        #控制机器人行动（场景id，行动类型，行动步骤，显示默认提示文字）
        control_robot_action(i, 0, 2)

        # 如果夹取点心第1步成功，则继续步骤2，3，4，5，6,7否则显示"夹取点心失败"
        if (result):
            control_robot_action(i, 3, 2) #夹取点心步骤2
            control_robot_action(i, 0, 2) #默认文字提示2
            control_robot_action(i, 3, 3) #夹取点心步骤3
            control_robot_action(i, 0, 2)#默认文字提示2
            control_robot_action(i, 3, 4) #夹取点心步骤4
            control_robot_action(i, 0, 2)#默认文字提示2
            control_robot_action(i, 3, 5) #夹取点心步骤5
            control_robot_action(i, 0, 2)#默认文字提示2
            control_robot_action(i, 3, 6) #夹取点心步骤6
            control_robot_action(i, 0, 2)#默认文字提示2
            control_robot_action(i, 3, 7) #夹取点心步骤7
            control_robot_action(i, 0, 2)#默认文字提示2
            control_robot_action(i, 0, 1, "夹点心结束")#文字提示
        else:
            control_robot_action(i, 0, 1, "夹点心失败")#文字提示

        # 拖地
        move_task_area(4) #移动到任务4 可执行区域内

        # 控制机器人行动（场景id，行动类型0是头部显示文字，行动步骤1，显示的文字）
        control_robot_action(i, 0, 1, "开始拖地")

        # 控制机器人行动（场景id，行动类型3是拖地，行动步骤1第一步）
        result = control_robot_action(i, 4, 1)

        #控制机器人行动（场景id，行动类型，行动步骤，显示默认提示文字）
        control_robot_action(i, 0, 2)

        # 如果拖地第1步成功，则继续步骤2，3，4；否则显示"拖地失败"
        if (result):
            control_robot_action(i, 4, 2) #拖地步骤2
            control_robot_action(i, 0, 2)  #默认文字提示2
            control_robot_action(i, 4, 3) #拖地步骤3
            control_robot_action(i, 0, 2) #默认文字提示2
            control_robot_action(i, 4, 4) #拖地步骤4
            control_robot_action(i, 0, 2) #默认文字提示2
            control_robot_action(i, 0, 1, "拖地结束")
        else:
            control_robot_action(i, 0, 1, "拖地失败")

        # 擦桌子
        move_task_area(5)#移动到任务5 可执行区域内

        # 控制机器人行动（场景id，行动类型0是头部显示文字，行动步骤1，显示的文字）
        control_robot_action(i, 0, 1, "开始擦桌子")
        # 控制机器人行动（场景id，行动类型5是擦桌子，行动步骤1第一步）
        result = control_robot_action(i, 5, 1)
        #控制机器人行动（场景id，行动类型，行动步骤，显示默认提示文字）
        control_robot_action(i, 0, 2)

        # 如果擦桌子第1步成功，则继续步骤2，3；否则显示"擦桌子失败"
        if (result):
            control_robot_action(i, 5, 2)  #擦桌子步骤2
            control_robot_action(i, 0, 2) #默认文字提示2
            control_robot_action(i, 5, 3) #擦桌子步骤3
            control_robot_action(i, 0, 2) #默认文字提示2
            control_robot_action(i, 0, 1, "擦桌子结束")
        else:
            control_robot_action(i, 0, 1, "擦桌子失败")


        # 控制窗帘
        # 控制机器人行动（场景id，行动类型0是头部显示文字，行动步骤1，显示的文字）
        control_robot_action(i, 0, 1, "关闭窗帘")
        # 控制机器人行动（场景id，行动类型8是控制窗帘，行动步骤1第一步） 关闭窗帘总共一个步骤
        result = control_robot_action(i, 8, 1)
        #控制机器人行动（场景id，行动类型，行动步骤，显示默认提示文字）
        control_robot_action(i, 0, 2)

        # 如果控制窗帘第1步成功，则继续步骤2，3；否则显示"控制窗帘失败"
        if (result):
            control_robot_action(i, 0, 1, "关闭窗帘成功") # 控制机器人行动（场景id，行动类型0是头部显示文字，行动步骤1，显示的文字）
        else:
            control_robot_action(i, 0, 1, "关闭窗帘失败") # 控制机器人行动（场景id，行动类型0是头部显示文字，行动步骤1，显示的文字）

        # 控制灯
        move_task_area(6)#移动到任务5 可执行区域内

        # 控制机器人行动（场景id，行动类型0是头部显示文字，行动步骤1，显示的文字）
        control_robot_action(i, 0, 1, "关筒灯")

        # 控制机器人行动（场景id，行动类型6是控制灯，行动步骤2第2步）
        result = control_robot_action(i, 6, 2)

        # 控制机器人行动（场景id，行动类型，行动步骤，显示默认提示文字）
        control_robot_action(i, 0, 2)
        if (result):
            control_robot_action(i, 0, 1, "关筒灯成功")# 控制机器人行动（场景id，行动类型0是头部显示文字，行动步骤1，显示的文字）
        else:
            control_robot_action(i, 0, 1, "关筒灯失败")# 控制机器人行动（场景id，行动类型0是头部显示文字，行动步骤1，显示的文字）

        # 控制灯
        control_robot_action(i, 0, 1, "开大厅灯")# 控制机器人行动（场景id，行动类型0是头部显示文字，行动步骤1，显示的文字）
        # 控制机器人行动（场景id，行动类型6是控制灯，行动步骤3第3步）
        result = control_robot_action(i, 6, 3)
        control_robot_action(i, 0, 2)# 控制机器人行动（场景id，行动类型，行动步骤，显示默认提示文字）
        if (result):
            control_robot_action(i, 0, 1, "开大厅灯成功")# 控制机器人行动（场景id，行动类型0是头部显示文字，行动步骤1，显示的文字）
        else:
            control_robot_action(i, 0, 1, "开大厅灯失败")# 控制机器人行动（场景id，行动类型0是头部显示文字，行动步骤1，显示的文字）

        # 搬椅子
        move_task_area(7)#移动到任务7可执行区域内

        # 控制机器人行动（场景id，行动类型0是头部显示文字，行动步骤1，显示的文字）
        control_robot_action(i, 0, 1, "开始搬椅子")

        # 控制机器人行动（场景id，行动类型7是搬椅子，行动步骤1第1步）
        result = control_robot_action(i, 7, 1)

        # 控制机器人行动（场景id，行动类型，行动步骤，显示默认提示文字）
        control_robot_action(i, 0, 2)

        if (result):
            control_robot_action(i, 7, 2) # 控制机器人行动（场景id，行动类型7是搬椅子，行动步骤2第2步）
            control_robot_action(i, 0, 2)# 控制机器人行动（场景id，行动类型，行动步骤，显示默认提示文字）
            control_robot_action(i, 0, 1, "搬椅子结束")# 控制机器人行动（场景id，行动类型0是头部显示文字，行动步骤1，显示的文字）
        else:
            control_robot_action(i, 0, 1, "搬椅子失败")# 控制机器人行动（场景id，行动类型0是头部显示文字，行动步骤1，显示的文字）

        # 控制窗帘
        # 控制机器人行动（场景id，行动类型0是头部显示文字，行动步骤1，显示的文字）
        control_robot_action(i, 0, 1, "打开窗帘")

        # 控制机器人行动（场景id，行动类型8是控制窗帘，行动步骤2第2步） 打开窗帘总共一个步骤
        result = control_robot_action(i, 8, 2)
        #控制机器人行动（场景id，行动类型，行动步骤，显示默认提示文字）
        control_robot_action(i, 0, 2)
        if (result):
            control_robot_action(i, 0, 1, "打开窗帘成功") # 控制机器人行动（场景id，行动类型0是头部显示文字，行动步骤1，显示的文字）
        else:
            control_robot_action(i, 0, 1, "打开窗帘失败") # 控制机器人行动（场景id，行动类型0是头部显示文字，行动步骤1，显示的文字）

        # 控制灯
        move_task_area(6)#移动到任务5 可执行区域内
        # 控制机器人行动（场景id，行动类型0是头部显示文字，行动步骤1，显示的文字）
        control_robot_action(i, 0, 1, "关大厅灯")
        # 控制机器人行动（场景id，行动类型6是控制灯，行动步骤4第4步） 关大厅灯总共一个步骤
        result = control_robot_action(i, 6, 4)
        #控制机器人行动（场景id，行动类型，行动步骤，显示默认提示文字）
        control_robot_action(i, 0, 2)

        # 如果控制窗帘第1步成功，则继续步骤2，3；否则显示"控制窗帘失败"
        if (result):
            control_robot_action(i, 0, 1, "关大厅灯成功")# 控制机器人行动（场景id，行动类型0是头部显示文字，行动步骤1，显示的文字）
        else:
            control_robot_action(i, 0, 1, "关大厅灯失败")# 控制机器人行动（场景id，行动类型0是头部显示文字，行动步骤1，显示的文字）

        # 控制机器人行动（场景id，行动类型，行动步骤，显示默认提示文字）
        control_robot_action(i, 0, 1, "开筒灯")

        # 控制机器人行动（场景id，行动类型6是控制灯，行动步骤1第1步）
        result = control_robot_action(i, 6, 1)

        # 控制机器人行动（场景id，行动类型，行动步骤，显示默认提示文字）
        control_robot_action(i, 0, 2)
        if (result):
            control_robot_action(i, 0, 1, "开筒灯成功")# 控制机器人行动（场景id，行动类型0是头部显示文字，行动步骤1，显示的文字）
        else:
            control_robot_action(i, 0, 1, "关筒灯失败")# 控制机器人行动（场景id，行动类型0是头部显示文字，行动步骤1，显示的文字）
