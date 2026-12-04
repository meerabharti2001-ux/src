from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution, FindExecutable

from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    this_pkg = FindPackageShare("fwd")
    this_urdf = PathJoinSubstitution([this_pkg, "urdf", "view.urdf.xacro"])
    robot_description = Command([FindExecutable(name="xacro")," ", this_urdf, " ", "gui:=", LaunchConfiguration("gui")])

    rviz_file = PathJoinSubstitution([this_pkg, "rviz", "view.rviz"])

    gui_arg = DeclareLaunchArgument("gui", default_value="true")
    
    joint_state_publisher_gui_node = Node(
                    package="joint_state_publisher_gui",
                    executable="joint_state_publisher_gui",
                    condition=IfCondition(LaunchConfiguration("gui")),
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
                    arguments=[ "-d", rviz_file],
                    condition=IfCondition(LaunchConfiguration("gui")),
                )
    
    return LaunchDescription([gui_arg, joint_state_publisher_gui_node, robot_state_publisher_node, rviz_node])