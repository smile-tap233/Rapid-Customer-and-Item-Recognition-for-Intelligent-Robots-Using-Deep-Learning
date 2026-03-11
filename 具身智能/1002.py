import sys
import time
import grpc
sys.path.append('./')
sys.path.append('../')
import numpy as np
import imageio
import GrabSim_pb2_grpc
import GrabSim_pb2

channel = grpc.insecure_channel('localhost:30001', options=[
    ('grpc.max_send_message_length', 1024*1024*1024),
    ('grpc.max_receive_message_length', 1024*1024*1024)
])

sim_client = GrabSim_pb2_grpc.GrabSimStub(channel)

def Init():
    sim_client.Init(GrabSim_pb2.NUL())


def AcquireAvailableMaps():
    AvailableMaps = sim_client.AcquireAvailableMaps(GrabSim_pb2.NUL())
    print(AvailableMaps)


def SetWorld(map_id=0, scene_num=1):
    print('------------------SetWorld----------------------')
    world = sim_client.SetWorld(GrabSim_pb2.BatchMap(count=scene_num, mapID=map_id))


def Observe(scene_id=0):
    print('------------------show_env_info----------------------')
    scene = sim_client.Observe(GrabSim_pb2.SceneID(value=scene_id))
    print(
        f"location:{[scene.location]}, rotation:{scene.rotation}\n",
        f"joints number:{len(scene.joints)}, fingers number:{len(scene.fingers)}\n",
        f"objects number: {len(scene.objects)}, walkers number: {len(scene.walkers)}\n",
        f"timestep:{scene.timestep}, timestamp:{scene.timestamp}\n",
        f"collision:{scene.collision}, info:{scene.info}")


def Reset(scene_id=0):
    print('------------------Reset----------------------')
    scene = sim_client.Reset(GrabSim_pb2.ResetParams(scene=scene_id))



def get_camera(part, scene_id=0):
    print('------------------get_camera----------------------')
    action = GrabSim_pb2.CameraList(cameras=part, scene=scene_id)
    return sim_client.Capture(action)


def save_image(img_data, path, index):
    im = img_data.images[0]
    d = np.frombuffer(im.data, dtype=im.dtype).reshape((im.height, im.width, im.channels))
    filename = f"{path}\\image_{index}.jpg"

    if d.shape[2] == 1:  # If the image has only one color channel
        d = d.squeeze()  # Remove the single color channel dimension
        d = (d * 255).astype(np.uint8)  # Convert to uint8 for grayscale image
        imageio.imwrite(filename, d, format='JPG', compress_level=0)  # Save as grayscale PNG
    else:
        imageio.imwrite(filename, d, format='JPG')  # Save as RGB PNG

    index += 1  # Increment the index for the next image
    return index

def control_walkers(scene_id=0):
    print('------------------control_walkers----------------------')
    #获取场景中的信息，包括行人、机器人、其他物体
    scene = sim_client.Observe(GrabSim_pb2.SceneID(value=scene_id))

    #    #预先给定 希望四个行人 行动到的终点位置
    walker_loc = [[240,700],[275,850],
                  [20,600],[20,400],[20,200],
                  [240,600],
                  [30, 800], [100, 1000], [180,1000],[200, 1000]]
    controls = []
    #for循环遍历，获取当前场景中的4个行人
    for i in range(10):
        #依次获取 希望每个行人行动到的终点位置
        loc = walker_loc[i]

        #pose 表示行人的终止位置姿态（x，y，正面朝向）"
        pose = GrabSim_pb2.Pose(X=loc[0], Y=loc[1], Yaw=270)

        # 在python列表对象controls中，添加组装成的行人控制对象，包括（行人id，是否随机行走，行走速度，行走终点）
        controls.append(GrabSim_pb2.WalkerControls.WControl(id=i, autowalk=False, speed=50, pose=pose))

    #使用本地python端sim_client中的控制行人方法ControlWalkers，
    # 向UE发送组装成GrabSim_pb2.WalkerControls类型的（行人控制信息controls，场景id scene_id）
    scene = sim_client.ControlWalkers(GrabSim_pb2.WalkerControls(controls=controls, scene=scene_id))
    return scene
def add_walkers(scene_id=0):
    print('------------------add_walkers----------------------')
    #想要创建的行人初始化所在的位置
    walker_loc = [[240,700],[275,850],
                  [20,600],[20,400],[20,200],
                  [240,600],
                  [30, 800], [100, 1000], [180,1000],[200, 1000],[-40,-200],
                  [0, 0], [150, -150],[240,400],[240,200],]
    walker_list = []
    for i in range(len(walker_loc)):
        #给每一个初始化的行人的开始坐标（x,y） 增加 （移动的方向，移动速度，目标点若发生不可达则行人搜索最近可达点的范围)
        #TIPS: 解释：目标点若发生不可达则行人搜索最近可达点的范围？
        # 以100为例子。表示 如果目标不可达，则以目标点为圆心，半径100的范围内搜索到最近可达点，移动到那个位置作为终点）

        #（移动的方向，移动速度，目标点若发生不可达则行人搜索最近可达点的范围) （0, 0, 100）
        loc = walker_loc[i] + [10, 0, 100]
        #把行人移动所需要的信息全部组装成一个行动Action对象(场景id，行动类型WalkTo，行动坐标)
        action = GrabSim_pb2.Action(scene=scene_id, action=GrabSim_pb2.Action.ActionType.WalkTo, values=loc)

        #仿真器客户端python端 发送行动指令到UE端(RDK端)
        scene = sim_client.Do(action)

        if (str(scene.info).find('unreachable') > -1):
            print('当前位置不可达,无法初始化NPC')
        else:
            # 将每条行动信息加入 一个walker_list列表对象
            walker_list.append(GrabSim_pb2.WalkerList.Walker(id=i, pose=GrabSim_pb2.Pose(X=loc[0], Y=loc[1], Yaw=90)))

    #只有可达的位置才能成功初始化行人，显示unreachable的地方不能初始化行人
    scene = sim_client.AddWalker(GrabSim_pb2.WalkerList(walkers=walker_list, scene=scene_id))
    return scene



def navigation_move(scene_id=0, map_id=0):
    print('------------------navigation_move----------------------')
    scene = sim_client.Observe(GrabSim_pb2.SceneID(value=scene_id))# 函数4(新增version2)：返回场景的状态信息
    walk_value = [scene.location.X, scene.location.Y, scene.rotation.Yaw] ##walk_value是当前机器人在场景中的xy坐标和正面朝向的角度 (X，Y, rotation)
    print("position:", walk_value)

    if map_id == 11:  # coffee
        #人为设定基于机器人当前位置移动到哪一些相对位置(相对于机器人当前位置的横坐标偏移和纵坐标偏移)
        v_list = [[200, 1200], [0, 880],[-45, 750], [70, -200]]
    #如果是其他场景，则机器人保持在原地不移动
    else:
        v_list = [[0.0, 0.0]]

    for walk_v in v_list:
        #给每一个机器人移动目标位置（x,y） 增加 （移动的方向，移动速度，目标点若发生不可达则机器人搜索最近可达点的范围)
        #                 即 [scene.rotation.Yaw - 90, 600, 100]
        #TIPS: 解释：目标点若发生不可达则机器人搜索最近可达点的范围？
        # 以100为例子。表示 如果目标不可达，则以目标点为圆心，半径100的范围内搜索到最近可达点，移动到那个位置作为终点）
        walk_v = walk_v + [scene.rotation.Yaw - 90, 780, 0]


        print("walk_v", walk_v)
        #把机器人移动所需要的信息全部组装成一个行动Action对象(场景id，行动类型WalkTo，行动坐标)
        action = GrabSim_pb2.Action(scene=scene_id, action=GrabSim_pb2.Action.ActionType.WalkTo, values=walk_v)

        #仿真器客户端python端 发送行动指令到UE端(RDK端)
        scene = sim_client.Do(action)


if __name__ == '__main__':
    map_id = 11  # 地图编号
    scene_num = 1  # 场景数量
    save_path = r'D:\HuaweiMoveData\Users\Smile\Desktop\Genshin1\Ann'

    print('------------ 初始化加载场景 ------------')
    Init()
    AcquireAvailableMaps()
    SetWorld(map_id, scene_num)
    time.sleep(5.0)
    index = 0
    i = 0
    add_walkers(i)  # 函数6(新增version2)：添加NPC
    time.sleep(1.0)  # 延时1秒，等待加载
    control_walkers(i)  # 函数7(新增version2)：控制NPC(移动)
    time.sleep(1.0)  #
    navigation_move(i, map_id)
    for i in range(100):  # Loop 1000 times for capturing images
        print(f'------------ Capturing Image {i+1} ------------')
        for i in range(scene_num):
            for camera_name in [GrabSim_pb2.CameraName.Head_Color]:
                img_data = get_camera([camera_name], i)
                save_image(img_data, save_path, i)
        index = save_image(img_data, save_path, index)