import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, TimerAction
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    mapping_cart_share = get_package_share_directory('mapping_cart_bringup')
    velodyne_pointcloud_share = get_package_share_directory('velodyne_pointcloud')

    robot_description_path = os.path.join(mapping_cart_share, 'urdf', 'mapping_cart.urdf')
    vlp16_calibration = os.path.join(velodyne_pointcloud_share, 'params', 'VLP16db.yaml')

    with open(robot_description_path, 'r') as urdf_file:
        robot_description = urdf_file.read()

    glim_config_path = PathJoinSubstitution([
        FindPackageShare('mapping_cart_bringup'),
        'config',
        'glim',
        'vlp16_only',
    ])

    lidar_device_ip = LaunchConfiguration('lidar_device_ip')
    lidar_port = LaunchConfiguration('lidar_port')
    lidar_frame_id = LaunchConfiguration('lidar_frame_id')
    lidar_rpm = LaunchConfiguration('lidar_rpm')
    lidar_cut_angle = LaunchConfiguration('lidar_cut_angle')
    lidar_gps_time = LaunchConfiguration('lidar_gps_time')
    lidar_time_offset = LaunchConfiguration('lidar_time_offset')
    lidar_timestamp_first_packet = LaunchConfiguration('lidar_timestamp_first_packet')
    glim_start_delay = LaunchConfiguration('glim_start_delay')
    dump_path = LaunchConfiguration('dump_path')
    debug = LaunchConfiguration('debug')

    velodyne_driver = Node(
        package='velodyne_driver',
        executable='velodyne_driver_node',
        name='velodyne_driver_node',
        output='both',
        parameters=[{
            'device_ip': ParameterValue(lidar_device_ip, value_type=str),
            'gps_time': ParameterValue(lidar_gps_time, value_type=bool),
            'time_offset': ParameterValue(lidar_time_offset, value_type=float),
            'enabled': True,
            'read_once': False,
            'read_fast': False,
            'repeat_delay': 0.0,
            'frame_id': ParameterValue(lidar_frame_id, value_type=str),
            'model': 'VLP16',
            'rpm': ParameterValue(lidar_rpm, value_type=float),
            'cut_angle': ParameterValue(lidar_cut_angle, value_type=float),
            'port': ParameterValue(lidar_port, value_type=int),
            'timestamp_first_packet': ParameterValue(lidar_timestamp_first_packet, value_type=bool),
        }],
    )

    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='both',
        parameters=[{
            'robot_description': robot_description,
        }],
    )

    velodyne_transform = Node(
        package='velodyne_pointcloud',
        executable='velodyne_transform_node',
        name='velodyne_transform_node',
        output='both',
        parameters=[{
            'calibration': vlp16_calibration,
            'model': 'VLP16',
            'min_range': 0.9,
            'max_range': 130.0,
            'view_direction': 0.0,
            'fixed_frame': '',
            'target_frame': '',
            'organize_cloud': False,
        }],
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
        DeclareLaunchArgument('lidar_device_ip', default_value='192.168.1.201'),
        DeclareLaunchArgument('lidar_port', default_value='2368'),
        DeclareLaunchArgument('lidar_frame_id', default_value='velodyne'),
        DeclareLaunchArgument('lidar_rpm', default_value='600.0'),
        DeclareLaunchArgument('lidar_cut_angle', default_value='0.0'),
        DeclareLaunchArgument('lidar_gps_time', default_value='false'),
        DeclareLaunchArgument('lidar_time_offset', default_value='0.0'),
        DeclareLaunchArgument('lidar_timestamp_first_packet', default_value='true'),
        DeclareLaunchArgument('glim_start_delay', default_value='2.0'),
        DeclareLaunchArgument('dump_path', default_value='/tmp/glim_vlp16_only'),
        DeclareLaunchArgument('debug', default_value='false'),
        robot_state_publisher,
        velodyne_driver,
        velodyne_transform,
        TimerAction(period=glim_start_delay, actions=[glim]),
    ])