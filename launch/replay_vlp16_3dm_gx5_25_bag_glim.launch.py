import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, RegisterEventHandler, TimerAction
from launch.conditions import IfCondition
from launch.event_handlers import OnShutdown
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
    enable_octomap = LaunchConfiguration('enable_octomap')
    octomap_resolution = LaunchConfiguration('octomap_resolution')
    octomap_max_range = LaunchConfiguration('octomap_max_range')
    octomap_occupancy_min_z = LaunchConfiguration('octomap_occupancy_min_z')
    octomap_occupancy_max_z = LaunchConfiguration('octomap_occupancy_max_z')
    projected_map_save_path = LaunchConfiguration('projected_map_save_path')
    debug = LaunchConfiguration('debug')

    save_projected_map_condition = IfCondition(enable_octomap)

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

    octomap_server = Node(
        package='octomap_server',
        executable='octomap_server_node',
        name='octomap_server',
        output='screen',
        condition=IfCondition(enable_octomap),
        remappings=[
            ('cloud_in', '/velodyne_points'),
        ],
        parameters=[{
            'frame_id': 'map',
            'resolution': ParameterValue(octomap_resolution, value_type=float),
            'sensor_model.max_range': ParameterValue(octomap_max_range, value_type=float),
            'occupancy_min_z': ParameterValue(octomap_occupancy_min_z, value_type=float),
            'occupancy_max_z': ParameterValue(octomap_occupancy_max_z, value_type=float),
            'incremental_2D_projection': True,
            'publish_free_space': True,
            'filter_speckles': True,
            'filter_ground_plane': False,
        }],
    )

    save_projected_map = RegisterEventHandler(
        OnShutdown(on_shutdown=[
            ExecuteProcess(
                cmd=[
                    'ros2', 'run', 'nav2_map_server', 'map_saver_cli',
                    '-t', '/projected_map',
                    '-f', projected_map_save_path,
                ],
                output='screen',
                condition=save_projected_map_condition,
            ),
        ])
    )

    return LaunchDescription([
        DeclareLaunchArgument('bag_path', default_value='/tmp/vlp16_imu_bag'),
        DeclareLaunchArgument('bag_rate', default_value='1.0'),
        DeclareLaunchArgument('glim_start_delay', default_value='2.0'),
        DeclareLaunchArgument('dump_path', default_value='/tmp/glim_vlp16_imu_bag_replay'),
        DeclareLaunchArgument('enable_octomap', default_value='false'),
        DeclareLaunchArgument('octomap_resolution', default_value='0.10'),
        DeclareLaunchArgument('octomap_max_range', default_value='20.0'),
        DeclareLaunchArgument('octomap_occupancy_min_z', default_value='0.06'),
        DeclareLaunchArgument('octomap_occupancy_max_z', default_value='0.12'),
        DeclareLaunchArgument('projected_map_save_path', default_value='/tmp/glim_projected_map'),
        DeclareLaunchArgument('debug', default_value='false'),
        robot_state_publisher,
        bag_play,
        TimerAction(period=glim_start_delay, actions=[glim]),
        TimerAction(period=glim_start_delay, actions=[octomap_server]),
        save_projected_map,
    ])