import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration

def generate_launch_description():
    # 1. 自分のパッケージのディレクトリを取得
    pkg_dir = get_package_share_directory('robot_nav2')
    
    # 2. nav2_bringup（公式起動パッケージ）のディレクトリを取得
    nav2_bringup_dir = get_package_share_directory('nav2_bringup')

    # 3. パラメータファイルのパスを設定
    params_file = os.path.join(pkg_dir, 'config', 'nav2_params.yaml')

    # --- 引数の宣言（コマンド実行時に変更できる設定） ---
    
    # シミュレーション時間を使うか？ (GazeboならTrue, 実機ならFalse)
    use_sim_time = DeclareLaunchArgument(
        'use_sim_time',
        default_value='True',
        description='Use simulation (Gazebo) clock if true')

    # SLAM（地図作成）モードで起動するか？
    # Trueにすると地図ファイルがなくても起動できます
    slam = DeclareLaunchArgument(
        'slam',
        default_value='False',
        description='Whether run a SLAM')

    # 地図ファイルのパス (SLAM=Falseの時に読み込む地図)
    map_dir = DeclareLaunchArgument(
        'map',
        default_value=os.path.join(pkg_dir, 'maps', 'my_map.yaml'), # 仮のパス
        description='Full path to map file to load')

    # --- Nav2の起動 ---
    nav2_bringup_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(nav2_bringup_dir, 'launch', 'bringup_launch.py')
        ),
        launch_arguments={
            'use_sim_time': LaunchConfiguration('use_sim_time'),
            'params_file': params_file,
            'slam': LaunchConfiguration('slam'),
            'map': LaunchConfiguration('map'),
            'autostart': 'True',  # 自動でActive状態にする
            'use_composition': 'True' # リソース節約のためコンポーネント起動
        }.items()
    )

    return LaunchDescription([
        use_sim_time,
        slam,
        map_dir,
        nav2_bringup_launch
    ])