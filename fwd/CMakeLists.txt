cmake_minimum_required(VERSION 3.8)
project(fwd)

find_package(ament_cmake REQUIRED)

install(
  DIRECTORY launch rviz urdf ros2_control config
  DESTINATION share/${PROJECT_NAME}
)

if(BUILD_TESTING)
  find_package(ament_cmake_pytest REQUIRED)
  ament_add_pytest_test(view_urdf_xacro test/test_view_urdf.py)
  ament_add_pytest_test(default_urdf_xacro test/test_default_urdf.py)

endif()


ament_package()
