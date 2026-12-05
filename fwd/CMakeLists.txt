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

  # Integration (launch) tests
  find_package(ament_cmake_ros REQUIRED)
  find_package(launch_testing_ament_cmake REQUIRED)
  
  function(add_ros_isolated_launch_test path)
    set(RUNNER "${ament_cmake_ros_DIR}/run_test_isolated.py")
    add_launch_test("${path}" RUNNER "${RUNNER}" ${ARGN})
  endfunction()
  add_ros_isolated_launch_test(test/test_view_launch.py)
  add_ros_isolated_launch_test(test/test_default_launch.py)

endif()


ament_package()
