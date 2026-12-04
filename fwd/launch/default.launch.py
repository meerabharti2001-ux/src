from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution, FindExecutable

from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():

    gui_args = DeclareLaunchArgument("gui", default_value="true")
    pkg_this = FindPackageShare("fwd")
    urdf_file = PathJoinSubstitution([pkg_this, "urdf", "default.urdf.xacro"])
    robot_description = Command([FindExecutable(name='xacro'), " ", urdf_file, " ", "gui:=", LaunchConfiguration("gui")])

    rviz_file = PathJoinSubstitution([pkg_this, "rviz", "odom.rviz"])

    config_file = PathJoinSubstitution([pkg_this, "config", "diffbot_controllers.yaml"])

    controller_manager_node = Node(
                    package="controller_manager",
                    executable="ros2_control_node",
                    name="controller_manager",
                    parameters=[{"update_rate": 10}],
                    output="both",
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
                        config_file,
                    ],
                )

    diffbot_base_controller_node = Node(
                        package="controller_manager",
                        executable="spawner",
                        name="abc",
                        arguments=[
                            "diffbot_base_controller",
                            "--param-file",
                            config_file,
                            "--controller-ros-args",
                            "-r ~/cmd_vel:=/cmd_vel",
                        ],
                    )

    return LaunchDescription([ gui_args, controller_manager_node, robot_state_publisher_node, rviz_node, joint_state_broadcaster_node, diffbot_base_controller_node])