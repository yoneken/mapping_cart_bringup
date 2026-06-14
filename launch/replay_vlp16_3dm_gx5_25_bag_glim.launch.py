import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, TimerAction
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    mapping_cart_share = get_package_share_directory('mapping_cart_bringup')
    robot_description_path = os.path.join(mapping_cart_share, 'urdf', 'mapping_cart.urdf')

    with open(robot_description_path, 'r') as urdf_file:
        robot_description = urdf_file.read()

    glim_config_path = PathJoinSubstitution([
        FindPackageShare('mapping_cart_bringup'),
        'config',
        'glim',
        'vlp16_3dm_gx5_25',
    ])

    bag_path = LaunchConfiguration('bag_path')
    bag_rate = LaunchConfiguration('bag_rate')
    glim_start_delay = LaunchConfiguration('glim_start_delay')
    dump_path = LaunchConfiguration('dump_path')
    debug = LaunchConfiguration('debug')

    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='both',
        parameters=[{
            'robot_description': robot_description,
        }],
    )

    bag_play = ExecuteProcess(
        cmd=[
            'ros2', 'bag', 'play',
            bag_path,
            '--rate', bag_rate,
        ],
        output='screen',
    )

    glim = Node(
        package='glim_ros',
        executable='glim_rosnode',
        name='glim_ros',
        output='screen',
        parameters=[{
            'config_path': glim_config_path,
            'dump_path': dump_path,
            'debug': ParameterValue(debug, value_type=bool),
        }],
    )

    return LaunchDescription([
        DeclareLaunchArgument('bag_path', default_value='/tmp/vlp16_imu_bag'),
        DeclareLaunchArgument('bag_rate', default_value='1.0'),
        DeclareLaunchArgument('glim_start_delay', default_value='2.0'),
        DeclareLaunchArgument('dump_path', default_value='/tmp/glim_vlp16_imu_bag_replay'),
        DeclareLaunchArgument('debug', default_value='false'),
        robot_state_publisher,
        bag_play,
        TimerAction(period=glim_start_delay, actions=[glim]),
    ])