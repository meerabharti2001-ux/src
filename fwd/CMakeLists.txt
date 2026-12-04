cmake_minimum_required(VERSION 3.8)
project(fwd)

find_package(ament_cmake REQUIRED)

install(
  DIRECTORY launch rviz urdf
  DESTINATION share/${PROJECT_NAME}
)

if(BUILD_TESTING)
  find_package(ament_cmake_pytest REQUIRED)
  ament_add_pytest_test(example_2_urdf_xacro test/test_urdf_xacro.py)
endif()


ament_package()
