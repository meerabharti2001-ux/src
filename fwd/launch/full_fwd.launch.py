from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition, UnlessCondition
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution, FindExecutable

from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from launch.launch_description_sources import PythonLaunchDescriptionSource

def generate_launch_description():

    gui_args = DeclareLaunchArgument(name = "gui", default_value="true")
    pkg_this = FindPackageShare("fwd")
    urdf_file = PathJoinSubstitution([pkg_this, "urdf", "full_fwd.urdf.xacro"])
    robot_description = Command([FindExecutable(name='xacro'), " ", urdf_file])

    rviz_file = PathJoinSubstitution([pkg_this, "rviz", "odom.rviz"])

    config_file = PathJoinSubstitution([pkg_this, "config", "diffbot_controllers.yaml"])

    world_args = DeclareLaunchArgument(name = "world", default_value="world_1.sdf")

    world_file = PathJoinSubstitution([pkg_this, "world", LaunchConfiguration("world")])

    launch_gz = IncludeLaunchDescription(
                    PythonLaunchDescriptionSource(
                        [
                            PathJoinSubstitution([FindPackageShare("ros_gz_sim"), "launch",  "gz_sim.launch.py"])
                        ]
                    ),
                    launch_arguments=[("gz_args", [" -r -v 3 ", world_file])], #rember the space after 3 is important
                    condition=IfCondition(LaunchConfiguration("gui")),
                )
    launch_gz_headless = IncludeLaunchDescription(
                        PythonLaunchDescriptionSource(
                        [
                            PathJoinSubstitution([FindPackageShare("ros_gz_sim"), "launch", "gz_sim.launch.py"])
                        ]
                    ),
                    launch_arguments=[("gz_args", ["--headless-rendering -s -r -v 3 ",  world_file])], #rember the space after 3 is important
                    condition=UnlessCondition(LaunchConfiguration("gui")),
                )

    gz_bridge_node = Node(
                    package="ros_gz_bridge",
                    executable="parameter_bridge",
                    arguments=["/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock", '/imu@sensor_msgs/msg/Imu[gz.msgs.IMU', '/lidar/scan@sensor_msgs/msg/LaserScan[gz.msgs.LaserScan', '/camera/image@sensor_msgs/msg/Image[gz.msgs.Image',
        '/camera/camera_info@sensor_msgs/msg/CameraInfo[gz.msgs.CameraInfo' ],
                    output="screen",
                )
    gz_create_node = Node(
                    package="ros_gz_sim",
                    executable="create",
                    output="screen",
                    arguments=[
                        "-topic", "/robot_description",
                        "-name", "diffbot",
                        "-allow_renaming", "true",
                    ],
                )


    robot_state_publisher_node = Node(
                    package="robot_state_publisher",
                    executable="robot_state_publisher",
                    output="both",
                    parameters=[
                        {"robot_description": robot_description}
                    ]
                )

    rviz_node = Node(
                    package="rviz2",
                    executable="rviz2",
                    name="rviz2",
                    output="log",
                    arguments=["-d", rviz_file],
                    condition=IfCondition(LaunchConfiguration("gui")),
                )

    joint_state_broadcaster_node = Node(
                    package="controller_manager",
                    executable="spawner",
                    name="abg",
                    arguments=[
                        "joint_state_broadcaster",
                        "--param-file",
                        config_file
                    ],
                )

    diffbot_base_controller_node = Node(
                        package="controller_manager",
                        executable="spawner",
                        name="abc",
                        arguments=[
                            "diffbot_base_controller",
                            "--param-file",
                            config_file
                        ],
                    )

    return LaunchDescription([world_args, gui_args, launch_gz, launch_gz_headless, gz_bridge_node, gz_create_node, robot_state_publisher_node, rviz_node, joint_state_broadcaster_node, diffbot_base_controller_node])