from launch import LaunchDescription
from launch_ros.parameter_descriptions import ParameterValue
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition, UnlessCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution, FindExecutable
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():

    gui_args = DeclareLaunchArgument(
                    "gui",
                    default_value="true",
                    description="Start RViz2 & gz automatically with this launch file.",
                )

    world_args = DeclareLaunchArgument(
                            "world",
                            default_value="lettuce_tag.sdf",
                            description="which world to be start",
                        )

    pkg_this = FindPackageShare("fwd")
    urdf_file = PathJoinSubstitution([pkg_this, "urdf", "bot.urdf"])
    robot_description = ParameterValue(Command(["cat ", urdf_file]), value_type=str)

    config_file = PathJoinSubstitution([pkg_this, "config", "controllers.yaml"])
    rviz_file = PathJoinSubstitution([pkg_this, "rviz", "odom.rviz"])

    pkg_world = FindPackageShare("worlds")
    
    world_file = PathJoinSubstitution([pkg_world, "agri", LaunchConfiguration("world")])

    gz_launch_file = IncludeLaunchDescription(
                    PythonLaunchDescriptionSource(
                        [
                            PathJoinSubstitution([FindPackageShare("ros_gz_sim"), "launch", "gz_sim.launch.py"])
                        ]
                    ),
                    launch_arguments=[("gz_args", [" -r -v 3 ", world_file])],
                    condition=IfCondition(LaunchConfiguration("gui")),
                )

    gz_launch_file_headless = IncludeLaunchDescription(
                    PythonLaunchDescriptionSource(
                        [
                            PathJoinSubstitution([FindPackageShare("ros_gz_sim"), "launch", "gz_sim.launch.py"])
                        ]
                    ),
                    launch_arguments=[("gz_args", ["--headless-rendering -s -r -v 3 ", world_file])],
                    condition=UnlessCondition(LaunchConfiguration("gui")),
                )

    gz_bridge_node = Node(
                package="ros_gz_bridge",
                executable="parameter_bridge",
                arguments=[
                    "/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock",
                    "/scan@sensor_msgs/msg/LaserScan[gz.msgs.LaserScan",
                    "/camera/image_raw@sensor_msgs/msg/Image[gz.msgs.Image",
                    "/camera/camera_info@sensor_msgs/msg/CameraInfo[gz.msgs.CameraInfo",
                    "/line_cam/image_raw@sensor_msgs/msg/Image[gz.msgs.Image",
                    "/imu@sensor_msgs/msg/Imu[gz.msgs.IMU",
                ],
                output="screen",
            )

    create_node = Node(
                    package="ros_gz_sim",
                    executable="create",
                    output="screen",
                    arguments=[
                        "-topic", "/robot_description",
                        "-name", "agri_bot",
                        "-allow_renaming", "true",
                        "-x", "0.0762",
                        "-y", "0.0950",
                        "-z", "0.0050",
                        "-Y", "1.5708",
                    ],
                )

    robot_state_publisher_node = Node(
                    package="robot_state_publisher",
                    executable="robot_state_publisher",
                    output="screen",
                    parameters=[{"use_sim_time": True, "robot_description": robot_description}]
                )

    joint_state_broadcaster_node = Node(
                package="controller_manager",
                executable="spawner",
                name="joint_state_broadcaster_spawner",
                arguments=[
                    "joint_state_broadcaster",
                    "--param-file",
                    config_file
                ],
            )
    diffdrive_controller_node = Node(
                    package="controller_manager",
                    executable="spawner",
                    name="controller_spawner",
                    arguments=[
                        "diff_drive_controller",
                        "--param-file",
                        config_file
                    ],
                )

    rviz_node = Node(
                    package="rviz2",
                    executable="rviz2",
                    name="rviz2",
                    output="log",
                    arguments=["-d", rviz_file],
                    condition=IfCondition(LaunchConfiguration("gui")),
                    parameters=[{"use_sim_time": True}]
                )

    return LaunchDescription([
        gui_args,
        world_args,
        gz_launch_file,
        gz_launch_file_headless,
        gz_bridge_node,
        robot_state_publisher_node,
        create_node,
        joint_state_broadcaster_node,
        diffdrive_controller_node,
        rviz_node
    ])