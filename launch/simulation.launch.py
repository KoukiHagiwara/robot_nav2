import os
from ament_index_python.packages import get_package_share_directory
from ament_index_python.packages import get_package_prefix
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument, ExecuteProcess, RegisterEventHandler
from launch.actions import AppendEnvironmentVariable
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, Command, PathJoinSubstitution
from launch.event_handlers import OnProcessExit
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue

def generate_launch_description():
    pkg_nav2_dir = get_package_share_directory('robot_nav2')
    pkg_ros_gz_sim = get_package_share_directory('ros_gz_sim')

    # パッケージのインストール先（install/share）を取得
    install_dir = get_package_prefix('robot_nav2')
    
    # "GZ_SIM_RESOURCE_PATH" にパスを追加するアクション
    # これで Gazebo が package://robot_nav2/... を見つけられるようになる
    gz_resource_path = AppendEnvironmentVariable(
        name='GZ_SIM_RESOURCE_PATH',
        value=os.path.join(install_dir, 'share')
    )

    # 1. Launch Arguments (設定引数)
    use_sim_time = LaunchConfiguration('use_sim_time', default='true')
    x_pose = LaunchConfiguration('x_pose', default='0.0')
    y_pose = LaunchConfiguration('y_pose', default='0.0')

    # 2. ロボットモデル(Xacro)の処理
    # modelsフォルダ内の robot.urdf.xacro を指定
    xacro_file = os.path.join(pkg_nav2_dir, 'models','robot', 'robot.urdf.xacro')
    
    # xacroコマンドを実行してURDFデータを取得
    robot_description_content = Command(['xacro ', xacro_file])
    
    # Robot State Publisher (URDFを配信するノード)
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[{
            'robot_description': ParameterValue(robot_description_content, value_type=str),
            'use_sim_time': use_sim_time
        }]
    )

    # 3. Gazebo Sim (Fortress) の起動
    world_file = os.path.join(pkg_nav2_dir, 'worlds', 'world.sdf')
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_ros_gz_sim, 'launch', 'gz_sim.launch.py')
        ),
        launch_arguments={'gz_args': '-r ' + world_file}.items(),
    )

    # 4. ロボットのスポーン (Gazeboの中にロボットを出現させる)
    spawn_entity = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-topic', 'robot_description', # RSPが配信しているtopicを使う
            '-name', 'my_robot',
            '-x', x_pose,
            '-y', y_pose,
            '-z', '0.1'
        ],
        output='screen'
    )

    # 5. Bridge (Gazebo <-> ROS2 の通信変換) [最重要]
    # トピック名の対応関係: ROS側@メッセージ型[Gazebo側メッセージ型
    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=[
            # Clock (Sim Time)
            '/clock@rosgraph_msgs/msg/Clock[ignition.msgs.Clock',
            # CMD_VEL (ROS -> Gazebo)
            '/cmd_vel@geometry_msgs/msg/Twist]ignition.msgs.Twist',
            # Odom (Gazebo -> ROS)
            '/odom@nav_msgs/msg/Odometry[ignition.msgs.Odometry',
            # TF (Gazebo -> ROS)
            '/tf@tf2_msgs/msg/TFMessage[ignition.msgs.Pose_V',
            # Lidar Scan (Gazebo -> ROS)
            '/scan@sensor_msgs/msg/LaserScan[ignition.msgs.LaserScan'
        ],
        output='screen'
    )

    # 6. Rviz2 の起動
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        #arguments=['-d', os.path.join(pkg_nav2_dir, 'config', 'nav2_default_view.rviz')], # 設定ファイルがあれば読む
        arguments=[],
        parameters=[{'use_sim_time': use_sim_time}],
        output='screen'
    )

    # 7. Nav2 Launch (あなたが作ったnav2.launch.py) の起動
    # SLAMモードをTrueにして、地図作成を有効化
    nav2_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_nav2_dir, 'launch', 'nav2.launch.py')
        ),
        launch_arguments={
            'use_sim_time': use_sim_time,
            'slam': 'True'  # SLAMモードON
        }.items()
    )

    return LaunchDescription([
        gz_resource_path,
        robot_state_publisher,
        gazebo,
        spawn_entity,
        bridge,
        nav2_launch,
        rviz_node
    ])