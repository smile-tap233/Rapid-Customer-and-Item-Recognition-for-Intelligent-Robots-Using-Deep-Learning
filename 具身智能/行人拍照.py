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

def add_walkers(scene_id=0):
    print('------------------add_walkers----------------------')
    walker_loc = [[50,-200],[80,-300]]
    walker_list = []
    for i in range(len(walker_loc)):
        loc = walker_loc[i] + [180, 0, 100]
        action = GrabSim_pb2.Action(scene=scene_id, action=GrabSim_pb2.Action.ActionType.WalkTo, values=loc)
        scene = sim_client.Do(action)
        if (str(scene.info).find('unreachable') > -1):
            print('当前位置不可达,无法初始化NPC')
        else:
            walker_list.append(GrabSim_pb2.WalkerList.Walker(id=i, pose=GrabSim_pb2.Pose(X=loc[0], Y=loc[1], Yaw=90)))
    scene = sim_client.AddWalker(GrabSim_pb2.WalkerList(walkers=walker_list, scene=scene_id))
    return scene
def control_walkers(scene_id=0):
    print('------------------control_walkers----------------------')
    scene = sim_client.Observe(GrabSim_pb2.SceneID(value=scene_id))
    walker_loc = [[50,500]]
    controls = []
    for i in range(1):
        loc = walker_loc[i]
        pose = GrabSim_pb2.Pose(X=loc[0], Y=loc[1], Yaw=360)
        controls.append(GrabSim_pb2.WalkerControls.WControl(id=i, autowalk=False, speed=500, pose=pose))
    scene = sim_client.ControlWalkers(GrabSim_pb2.WalkerControls(controls=controls, scene=scene_id))
    return scene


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


if __name__ == '__main__':
    map_id = 11  # 地图编号
    scene_num = 1  # 场景数量
    save_path = r'D:\HuaweiMoveData\Users\Smile\Desktop\Genshin1\Ann'
    print('------------ 初始化加载场景 ------------')
    Init()
    AcquireAvailableMaps()
    SetWorld(map_id, scene_num)
    time.sleep(5.0)
    i=0
    add_walkers(i)
    time.sleep(1.0)  # 延时1秒，等待加载
    control_walkers(i)
    time.sleep(1.0)# 函数7(新增version2)：控制NPC(移动)
    # index = 0
    # i = 0
    # for i in range(20):  # Loop 1000 times for capturing images
    #     print(f'------------ Capturing Image {i+1} ------------')
    #     for i in range(scene_num):
    #         for camera_name in [GrabSim_pb2.CameraName.Chest_Color]:
    #             img_data = get_camera([camera_name], i)
    #             save_image(img_data, save_path, i)
    #     index = save_image(img_data, save_path, index)