import sys
import time
import grpc
sys.path.append('./')
sys.path.append('../')
import numpy as np
import imageio
import random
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
                  [20,600],[20,400],
                  [240,600],
                  [30, 800], [100, 1000], [180,1000],[200, 1000]]
    controls = []
    #for循环遍历，获取当前场景中的4个行人
    for i in range(9):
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
                  [20,600],[20,400],
                  [240,600],
                  [30, 800], [100, 1000], [180,1000],[200, 1000],[-40,-200],
                  [240,400],[240,200],]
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

def generate_random_position():
    return [random.uniform(-200, 300), random.uniform(-200, 1200)]

def is_position_reachable(position):
    # 判断位置是否可达的逻辑，这里需要根据具体情况进行实现
    return True  # 假设所有位置都是可达的

def navigation_move(scene_id=0, map_id=0):
    print('------------------navigation_move----------------------')
    scene = sim_client.Observe(GrabSim_pb2.SceneID(value=scene_id))
    walk_value = [scene.location.X, scene.location.Y, scene.rotation.Yaw]
    print("position:", walk_value)
    if map_id == 11:  # coffee
        while True:
            random_position = generate_random_position()
            if is_position_reachable(random_position):
                walk_v = random_position + [scene.rotation.Yaw - 90, 780, 0]
                action = GrabSim_pb2.Action(scene=scene_id, action=GrabSim_pb2.Action.ActionType.WalkTo, values=walk_v)
                scene = sim_client.Do(action)
                break
    else:
        # 如果不是在咖啡地图，可以进行其他操作
        print('坐标在地图外面')
        pass

def gen_objs(scene_id=0, h=80):
    print('------------------gen_objs----------------------')
    scene = sim_client.Observe(GrabSim_pb2.SceneID(value=scene_id))
    ginger_loc = [scene.location.X, scene.location.Y, scene.location.Z]

    obj_list = [
        GrabSim_pb2.ObjectList.Object(x=ginger_loc[0] - 10, y=ginger_loc[1] - 50, z=h+20, roll=0, pitch=0, yaw=90, type=61),
        GrabSim_pb2.ObjectList.Object(x=ginger_loc[0] - 10, y=ginger_loc[1] - 250, z=h+20, roll=0, pitch=0, yaw=180, type=39),
        GrabSim_pb2.ObjectList.Object(x=ginger_loc[0] - 10, y=ginger_loc[1] - 450, z=h+20, roll=0, pitch=0, yaw=270, type=3),
        GrabSim_pb2.ObjectList.Object(x=ginger_loc[0] - 10, y=ginger_loc[1] - 650, z=h+20, roll=0, pitch=0, yaw=60, type=14),
        GrabSim_pb2.ObjectList.Object(x=ginger_loc[0] - 240, y=ginger_loc[1] - 700, z=h+20, roll=0, pitch=0, yaw=0,type=48),
        GrabSim_pb2.ObjectList.Object(x=ginger_loc[0] - 340, y=ginger_loc[1] - 100, z=h+20, roll=0, pitch=0, yaw=80, type=77),
        GrabSim_pb2.ObjectList.Object(x=ginger_loc[0] - 240, y=ginger_loc[1] - 300, z=h+20, roll=0, pitch=0, yaw=60, type=40),
        GrabSim_pb2.ObjectList.Object(x=ginger_loc[0] - 240, y=ginger_loc[1] - 100, z=h+20, roll=0, pitch=0, yaw=70, type=31),
        GrabSim_pb2.ObjectList.Object(x=ginger_loc[0] - 240, y=ginger_loc[1] + 100, z=h+20, roll=0, pitch=0, yaw=40, type=28),
        GrabSim_pb2.ObjectList.Object(x=ginger_loc[0] - 240, y=ginger_loc[1] + 300, z=h + 20, roll=0, pitch=0, yaw=120,type=0),
        GrabSim_pb2.ObjectList.Object(x=ginger_loc[0] - 200, y=ginger_loc[1] - 450, z=h + 30, roll=0, pitch=0, yaw=160,type=37)
    ]
    scene = sim_client.AddObjects(GrabSim_pb2.ObjectList(objects=obj_list, scene=scene_id))


if __name__ == '__main__':
    map_id = 11  # 地图编号
    scene_num = 1  # 场景数量
    save_path = r'D:\AN'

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
    gen_objs(i, 83)
    time.sleep(1.0)
    navigation_move(i, map_id)